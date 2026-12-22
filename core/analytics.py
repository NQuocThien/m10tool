"""Offline YouTube Studio snapshots. Times without an offset use Vietnam time."""
import csv
import io
import json
import math
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

VN = timezone(timedelta(hours=7))


def timestamp(text, *, latest=False):
    s = (text or "").strip()
    date_only = ":" not in s
    s = re.sub(r"(\d+) thg (\d+),? (\d{4})", r"\1/\2/\3", s, flags=re.I)
    try:
        value = datetime.fromisoformat(s)
    except ValueError:
        for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y",
                    "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%Y/%m/%d"):
            try:
                value = datetime.strptime(s, fmt)
                break
            except ValueError:
                continue
        else:
            return None
    if latest and date_only:
        value += timedelta(days=1, microseconds=-1)
    return value.replace(tzinfo=VN) if value.tzinfo is None else value.astimezone(VN)


def number(s, *, count=False):
    raw = re.sub(r"[\s%]", "", s or "")
    if count and re.fullmatch(r"-?\d{1,3}([,.]\d{3})+", raw):
        raw = raw.replace(".", "").replace(",", "")
    elif "," in raw and "." in raw:
        raw = raw.replace("." if raw.rindex(",") > raw.rindex(".") else ",", "")
    try:
        n = float(raw.replace(",", "."))
        return n if math.isfinite(n) and (not count or n.is_integer()) else None
    except ValueError:
        return None


def duration(s):
    parts = s.split(":")
    if len(parts) > 3:
        return None
    value = 0
    for i, part in enumerate(parts):
        n = number(part)
        if n is None or n < 0 or (i and n >= 60):
            return None
        value = value * 60 + n
    return value or None


def decide(v, bm):
    apv, stayed, ctr = v["apv_pct"], v["viewed_pct"], v["ctr_pct"]
    if v["format"] == "UNKNOWN":
        return "MISSING_FORMAT", "Bổ sung loại nội dung để phân tích."
    if v["format"] == "LONG":
        if ctr is not None and ctr < bm["long_ctr_danger_pct"]:
            return "LONG_LOW_CTR", "Thử tiêu đề và ảnh bìa khác, kiểm tra lượng hiển thị."
        if apv is not None and apv < 35:
            return "LONG_LOW_APV", "Kiểm tra biểu đồ giữ chân trước khi kết luận vị trí mất người xem."
        return "NORMAL", "Theo dõi video dài."
    if v["age_hours"] is None:
        return "MISSING_DATE", "Thiếu ngày đăng hợp lệ hoặc mốc chốt số liệu."
    if v["age_hours"] < 0:
        return "INVALID_DATE", "Mốc chốt sớm hơn ngày đăng."
    if v["age_hours"] < bm.get("min_age_hours", 48):
        return "WAIT_48H", "Chưa đủ thời gian quan sát."
    if apv is None or v["views"] is None:
        return "MISSING_METRICS", "Cần cả lượt xem và tỷ lệ xem trung bình (APV)."
    if stayed is not None and stayed < bm["short_viewed_danger_pct"]:
        return "HOOK_SWIPE_FAILURE", "Thử mở bằng hình thiết bị và câu hỏi trực tiếp."
    if apv < bm["short_apv_danger_pct"]:
        if (v["duration_sec"] or 0) >= bm["short_hard_cap_sec"]:
            return "RETENTION_DROP_TOO_LONG", "Thử bản ngắn hơn, so sánh tỷ lệ xem."
        return "RETENTION_DROP_MID", "Xem điểm rơi trên biểu đồ giữ chân."
    if apv >= bm["short_apv_expand_gate_pct"]:
        if v["views"] >= bm["short_views_expand_gate"]:
            return "EXPAND_TO_LONG_16x9", "Có thể mở rộng nếu có phép đo hoặc góc giải thích mới."
        if v["views"] >= 800:
            return "PROMISING_PROBE", "Theo dõi thêm lượt xem có chủ đích và bình luận."
    return "NORMAL", "So sánh với các Short cùng tuổi."


def parse_snapshot(csv_path, bm, aliases, as_of=None):
    raw = Path(csv_path).read_text(encoding="utf-8-sig").lstrip("\r\n")
    header = raw.splitlines()[0] if raw.strip() else ""
    delim = max((",", ";", "\t"), key=header.count)
    reader = csv.DictReader(io.StringIO(raw), delimiter=delim)
    headers = {h.strip().casefold(): h for h in reader.fieldnames or []}
    columns = {key: next((headers[a] for a in names if a in headers), "")
               for key, names in aliases.items()}
    if not (columns["content_id"] or columns["title"]):
        return {"error": "CSV thiếu cột ID hoặc tiêu đề video.", "videos": []}
    snapshot = timestamp(as_of) if as_of else None
    if as_of and snapshot is None:
        raise ValueError("Mốc chốt không hợp lệ. Ví dụ 2026-12-10T19:30+07:00")
    videos, warnings, seen = [], [], set()
    for row in reader:
        def field(key):
            return (row.get(columns[key]) or "").strip()
        cid, title = field("content_id"), field("title")
        if not (cid or title) or {cid.casefold(), title.casefold()} & {"tổng", "total", "tổng cộng"}:
            continue
        if None in row:
            warnings.append(f"Dòng {reader.line_num} thừa cột, đã bỏ qua.")
            continue
        if cid and cid in seen:
            warnings.append(f"Trùng ID {cid}, chỉ lấy lần đầu.")
            continue
        seen.add(cid)
        pub = timestamp(field("publish_time"), latest=True)
        at = snapshot or timestamp(field("as_of"))
        seconds = duration(field("duration_sec"))
        kind = field("kind").casefold()
        if kind in ("long", "long-form", "video", "videos", "video dài"):
            fmt = "LONG"
        elif kind in ("short", "shorts", "video ngắn", "video shorts") or "#shorts" in title.casefold():
            fmt = "SHORT"
        elif seconds and seconds > 180:
            fmt = "LONG"
        else:
            fmt = "UNKNOWN"
        v = dict(content_id=cid, title=title or cid, format=fmt, duration_sec=seconds,
                 published_at=field("publish_time") if pub else None,
                 as_of=at.isoformat() if at else None,
                 age_hours=(at-pub).total_seconds()/3600 if at and pub else None)
        for key in ("views", "engaged_views", "apv_pct", "viewed_pct", "ctr_pct",
                    "subs", "watch_hours", "impressions"):
            is_count = key in ("views", "engaged_views", "subs", "impressions")
            n = number(field(key), count=is_count)
            if n is not None and ((n < 0 and key != "subs") or
                                  (n > 100 and key in ("viewed_pct", "ctr_pct"))):
                n = None
            v[key] = int(n) if is_count and n is not None else n
        v["verdict"], v["action"] = decide(v, bm)
        videos.append(v)
    videos.sort(key=lambda v: (v["engaged_views"] if v["engaged_views"] is not None
                                else -1, v["views"] or 0), reverse=True)
    def total(key):
        return sum(v[key] or 0 for v in videos)
    views = total("views")
    return dict(videos=videos, total_videos=len(videos), total_views=views,
                total_engaged_views=total("engaged_views") if any(
                    v["engaged_views"] is not None for v in videos) else None,
                total_watch_hours=round(total("watch_hours"), 2), total_subs=total("subs"),
                sub_conversion_pct=round(total("subs")*100/views, 3) if views else None,
                expand_winners_count=sum(v["verdict"] == "EXPAND_TO_LONG_16x9" for v in videos),
                warnings=warnings, missing_columns=[k for k, h in columns.items() if not h])


def track_snapshots(report, db_path):
    """Compare only matching IDs at explicitly dated snapshots. Re-import is idempotent."""
    if "error" in report:
        return
    from contextlib import closing
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS snapshots (id TEXT, at TEXT, data TEXT, PRIMARY KEY(id, at))")
        for v in report["videos"]:
            if not v["content_id"] or not v["as_of"]:
                report["warnings"].append(f"Không lưu {v['title']} vì thiếu ID hoặc mốc chốt.")
                continue
            key = v["content_id"], v["as_of"]
            prev = db.execute("SELECT at,data FROM snapshots WHERE id=? AND at<? ORDER BY at DESC LIMIT 1", key).fetchone()
            db.execute("INSERT OR REPLACE INTO snapshots VALUES (?,?,?)", (*key, json.dumps(v, ensure_ascii=False)))
            if prev:
                old = json.loads(prev[1])
                v["previous_at"] = prev[0]
                v["delta"] = {k: round(v[k]-old[k], 3) for k in
                              ("views", "engaged_views", "subs", "apv_pct", "ctr_pct")
                              if v[k] is not None and old.get(k) is not None}
