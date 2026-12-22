#!/usr/bin/env python3
"""V4 • báo cáo sản xuất và số liệu YouTube Studio theo từng lần xuất."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SKILL_DIR.parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))
from core.analytics import parse_snapshot, track_snapshots
from core.duration import media_seconds
from core import standards

DEFAULT_PROFILE_PATH = SKILL_DIR / "assets" / "channel_profile.json"
DEFAULT_PROJECTS_DIR = REPO_ROOT / "projects"
IGNORED_PROJECTS = {"demo_test", "sample_template", "__pycache__"}

EPISODE_BADGE_RE = re.compile(r"\b(tập|tap|ep|episode|part)\s*\d+(\s*/\s*\d+)?\b", re.IGNORECASE)
SPOILER_PATTERNS = [
    re.compile(r"giống hệt nhau", re.IGNORECASE),
    re.compile(r"chỉ tốn tiền", re.IGNORECASE),
    re.compile(r"không có tác dụng", re.IGNORECASE),
    re.compile(r"vô tác dụng", re.IGNORECASE),
    re.compile(r"không hề tiết kiệm", re.IGNORECASE),
]

CSV_COLUMN_ALIASES: dict[str, list[str]] = {
    "content_id": ["nội dung", "content", "video id", "mã video"],
    "title": ["tiêu đề video", "video title", "title", "tiêu đề"],
    "kind": ["content type", "type", "loại nội dung", "định dạng", "loại video"],
    "as_of": ["as of", "as_of", "snapshot time", "chốt số liệu"],
    "engaged_views": ["engaged views", "lượt xem có chủ đích", "số lượt xem có chủ đích"],
    "publish_time": ["thời gian xuất bản video", "video publish time", "publish time", "published at", "ngày xuất bản", "published_at"],
    "duration_sec": ["thời lượng", "duration"],
    "views": ["số lượt xem", "views", "lượt xem"],
    "watch_hours": ["thời gian xem (giờ)", "watch time (hours)"],
    "subs": ["số người đăng ký", "subscribers", "người đăng ký"],
    "apv_pct": [
        "tỷ lệ phần trăm đã xem trung bình (%)",
        "average percentage viewed (%)",
        "tỷ lệ xem trung bình (%)",
    ],
    "viewed_pct": [
        "đã chọn xem (%)", "ở lại xem (%)", "tỷ lệ tiếp tục xem (%)", "đã tiếp tục xem (%)",
        "viewed (%)",
        "stayed to watch (%)",
        "tỷ lệ chọn xem (%)",
    ],
    "impressions": ["số lượt hiển thị", "impressions"],
    "ctr_pct": [
        "tỷ lệ nhấp của số lượt hiển thị (%)",
        "impressions click-through rate (%)",
        "ctr (%)",
    ],
}


def load_channel_profile(profile_path: Path = DEFAULT_PROFILE_PATH) -> dict[str, Any]:
    with open(profile_path, "r", encoding="utf-8") as f:
        profile = json.load(f)
    profile["benchmarks"].update(
        short_ideal_sec_min=standards.SHORT_TARGET_MIN,
        short_ideal_sec_max=standards.SHORT_TARGET_MAX,
        short_hard_cap_sec=standards.SHORT_MAX_DURATION_SEC,
        short_max_scenes=standards.SHORT_IDEAL_MAX_SCENES,
    )
    return profile


def classify_text_pillar(text: str, profile: dict[str, Any]) -> tuple[str, str, str]:
    """Return (tier, pillar_key, pillar_label). Tier in {'CORE', 'BRIDGE', 'OFF_PILLAR', 'UNKNOWN'}."""
    haystack = text.lower().replace("_", " ")
    best_match: tuple[int, str, str, str] = (0, "UNKNOWN", "unknown", "Chưa phân loại")

    for p_key, p_cfg in profile.get("off_pillar_traps", {}).items():
        hits = sum(1 for kw in p_cfg.get("keywords", []) if kw.lower().replace("_", " ") in haystack)
        if hits > best_match[0]:
            best_match = (hits, "OFF_PILLAR", p_key, p_cfg.get("label", p_key))

    for p_key, p_cfg in profile.get("bridge_pillars", {}).items():
        hits = sum(1 for kw in p_cfg.get("keywords", []) if kw.lower().replace("_", " ") in haystack)
        if hits > best_match[0]:
            best_match = (hits, "BRIDGE", p_key, p_cfg.get("label", p_key))

    for p_key, p_cfg in profile.get("core_pillars", {}).items():
        hits = sum(1 for kw in p_cfg.get("keywords", []) if kw.lower().replace("_", " ") in haystack)
        if hits > best_match[0]:
            best_match = (hits, "CORE", p_key, p_cfg.get("label", p_key))

    return best_match[1], best_match[2], best_match[3]


def _extract_first_lines(path: Path, max_chars: int = 800) -> str:
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:max_chars]
    except OSError:
        return ""


def _count_script_lines(path: Path) -> int:
    if not path.exists():
        return 0
    lines = [
        ln.strip()
        for ln in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    return len(lines)


def audit_single_project(proj_dir: Path, profile: dict[str, Any]) -> dict[str, Any]:
    bm = profile["benchmarks"]
    slug = proj_dir.name

    has_short_script = (proj_dir / "script_short_vi.txt").exists()
    has_long_script = (proj_dir / "script_vi.txt").exists()
    shorts_cfg_path = proj_dir / "shorts_config_vi.json"

    if has_short_script and not has_long_script:
        mode = "V3_SHORT_FIRST"
    elif has_short_script and has_long_script:
        mode = "V3_EXPANDED"
    elif shorts_cfg_path.exists():
        mode = "LEGACY_SLICED"
    else:
        mode = "LONG_ONLY"

    sample_text = " ".join(
        [
            slug,
            _extract_first_lines(proj_dir / "script_short_vi.txt", 600),
            _extract_first_lines(proj_dir / "script_vi.txt", 600),
            _extract_first_lines(shorts_cfg_path, 600),
        ]
    )
    tier, pillar_key, pillar_label = classify_text_pillar(sample_text, profile)

    risks: list[str] = []
    if tier == "OFF_PILLAR":
        risks.append("AUDIENCE_WHIPLASH: Chủ đề gia dụng/lọc nước lệch khỏi tệp Điện - Di động - Xe điện.")
    elif tier == "BRIDGE":
        risks.append("BRIDGE_TOPIC: Nhánh phụ, kiểm tra dữ liệu khán giả.")

    if (proj_dir / "studio_v4.json").exists():
        mode = mode.replace("V3_", "V4_")

    shorts_summary: list[dict[str, Any]] = []
    if shorts_cfg_path.exists():
        try:
            cfg_items = json.loads(shorts_cfg_path.read_text(encoding="utf-8"))
            if isinstance(cfg_items, dict):
                cfg_items = [cfg_items]
        except Exception as exc:
            cfg_items = []
            risks.append(f"CONFIG_ERROR: Không đọc được shorts_config_vi.json ({exc}).")

        if len(cfg_items) > 2 and mode == "LEGACY_SLICED":
            risks.append(f"SELF_CANNIBALIZATION: Cắt {len(cfg_items)} tập Shorts từ 1 bài dài dễ gây bão hòa trùng lặp.")

        for idx, ep in enumerate(cfg_items, 1):
            ep_id = ep.get("id", f"short_{idx:02d}")
            scenes = ep.get("scenes", [])
            badge = f"{ep.get('badge', '')} {ep.get('thumb_sub_badge', '')}"
            yt_titles = ep.get("yt_titles", [])
            first_title = yt_titles[0] if yt_titles else ""

            rendered_mp4 = proj_dir / "shorts_vi" / f"{ep_id}.mp4"
            duration = media_seconds(rendered_mp4) if rendered_mp4.is_file() else None
            if duration is None:
                risks.append(f"DURATION_UNKNOWN ({ep_id}): Chưa xuất hoặc không đo được MP4.")
            elif duration >= bm["short_hard_cap_sec"]:
                risks.append(f"DURATION_CRITICAL ({ep_id}): {standards.duration_warning(duration)}")
            elif standards.duration_warning(duration):
                risks.append(f"DURATION_TARGET ({ep_id}): {standards.duration_warning(duration)}")

            if len(scenes) > bm["short_max_scenes"]:
                risks.append(f"SCENE_OVERLOAD ({ep_id}): {len(scenes)} cảnh (khuyến nghị <= {bm['short_max_scenes']}).")

            if EPISODE_BADGE_RE.search(badge):
                risks.append(f"SERIES_BADGE ({ep_id}): Chứa nhãn 'TẬP X/N' gây tâm lý ngại xem trên Shorts Feed.")

            clean_title = re.sub(r"#\S+", "", first_title).strip()
            if len(clean_title) > standards.SHORT_TITLE_MAX:
                risks.append(f"LONG_SHORT_TITLE ({ep_id}): Tiêu đề {len(clean_title)} ký tự (mục tiêu tối đa {standards.SHORT_TITLE_MAX}).")
            for pat in SPOILER_PATTERNS:
                if pat.search(clean_title):
                    risks.append(f"SPOILER_TITLE ({ep_id}): Tiêu đề tiết lộ kết luận sớm ('{pat.pattern}').")

            shorts_summary.append(
                {
                    "id": ep_id,
                    "scenes_count": len(scenes),
                    "duration_sec": round(duration, 3) if duration else None,
                    "title": first_title,
                }
            )

    long_mp4 = proj_dir / f"{slug}_vi.mp4"
    long_thumb_candidates = [
        proj_dir / f"{slug}_vi_thumb.jpg",
        proj_dir / f"{slug}_vi_thumb.png",
        proj_dir / "thumbnail_vi.jpg",
        proj_dir / "thumbnail_vi.png",
    ]
    has_long_mp4 = long_mp4.exists()
    has_long_thumb = any(p.exists() for p in long_thumb_candidates)
    if has_long_mp4 and not has_long_thumb:
        risks.append("MISSING_16x9_THUMB: Đã xuất video dài MP4 nhưng thiếu ảnh Thumbnail 16:9 riêng.")

    # Use core narrative files for timeline sorting so batch-regenerating configs doesn't skew order
    anchor_files = [
        proj_dir / "script_short_vi.txt",
        proj_dir / "script_vi.txt",
        long_mp4,
        shorts_cfg_path,
    ]
    existing_anchors = [p.stat().st_mtime for p in anchor_files if p.exists()]
    mtime = max(existing_anchors) if existing_anchors else proj_dir.stat().st_mtime

    return {
        "slug": slug,
        "updated_at": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M"),
        "updated_date": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d"),
        "mtime": mtime,
        "mode": mode,
        "tier": tier,
        "pillar_key": pillar_key,
        "pillar_label": pillar_label,
        "short_lines": _count_script_lines(proj_dir / "script_short_vi.txt"),
        "long_lines": _count_script_lines(proj_dir / "script_vi.txt"),
        "has_long_mp4": has_long_mp4,
        "has_long_thumb": has_long_thumb,
        "shorts": shorts_summary,
        "risks": risks,
    }


def audit_projects_archive(
    projects_dir: Path = DEFAULT_PROJECTS_DIR,
    profile: dict[str, Any] | None = None,
    only_project: str | None = None,
) -> dict[str, Any]:
    if profile is None:
        profile = load_channel_profile()

    if not projects_dir.is_dir():
        return {"projects": [], "channel_alerts": ["Không tìm thấy thư mục projects/."], "recommended_next_pillars": []}

    dirs = [
        d
        for d in projects_dir.iterdir()
        if d.is_dir()
        and d.name not in IGNORED_PROJECTS
        and not d.name.startswith("_")
        and (only_project is None or d.name == only_project)
    ]
    projects = [audit_single_project(d, profile) for d in dirs]
    projects.sort(key=lambda x: x["mtime"], reverse=True)

    channel_alerts: list[str] = []
    if len(projects) >= 2 and only_project is None:
        recent_3 = projects[:3]
        off_recent = [p["slug"] for p in recent_3 if p["tier"] == "OFF_PILLAR"]
        if off_recent:
            channel_alerts.append(
                f"WHIPLASH_ACTIVE: {len(off_recent)}/3 dự án gần nhất lệch sang Gia dụng/Lọc nước ({', '.join(off_recent)}). "
                "Kiểm tra lịch xuất bản thực tế."
            )

        max_consec = profile["benchmarks"]["max_consecutive_same_pillar"]
        if len(projects) > max_consec:
            first_pillar = projects[0]["pillar_key"]
            streak = 0
            for p in projects:
                if p["pillar_key"] == first_pillar and first_pillar != "unknown":
                    streak += 1
                else:
                    break
            if streak > max_consec:
                channel_alerts.append(
                    f"SUB_NICHE_FATIGUE: {streak} dự án liên tiếp trùng nhánh '{projects[0]['pillar_label']}'. "
                    "Hãy xoay sang nhánh Core khác ngay bài kế tiếp."
                )

    # Compute least recently used Core Pillars
    core_keys = list(profile.get("core_pillars", {}).keys())
    last_seen_rank: dict[str, int] = {k: 999 for k in core_keys}
    for idx, p in enumerate(projects):
        pk = p["pillar_key"]
        if pk in last_seen_rank and last_seen_rank[pk] == 999:
            last_seen_rank[pk] = idx

    sorted_next = sorted(core_keys, key=lambda k: last_seen_rank[k], reverse=True)
    recommended_next = [
        {
            "pillar_key": k,
            "label": profile["core_pillars"][k]["label"],
            "projects_ago": "Chưa có dự án nào" if last_seen_rank[k] == 999 else f"Cách đây {last_seen_rank[k] + 1} dự án",
        }
        for k in sorted_next
    ]

    return {
        "projects": projects,
        "channel_alerts": channel_alerts,
        "recommended_next_pillars": recommended_next,
    }


def parse_youtube_csv(csv_path: Path, profile=None, as_of=None):
    return parse_snapshot(csv_path, (profile or load_channel_profile())["benchmarks"],
                          CSV_COLUMN_ALIASES, as_of)


def evaluate_topic_proposal(
    topic_query: str,
    projects_dir: Path = DEFAULT_PROJECTS_DIR,
    profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if profile is None:
        profile = load_channel_profile()

    archive = audit_projects_archive(projects_dir, profile)
    projects = archive["projects"]
    tier, pillar_key, pillar_label = classify_text_pillar(topic_query, profile)

    norm_tokens = {
        tok
        for tok in re.findall(r"[a-zA-Z0-9À-ỹ]+", topic_query.lower())
        if len(tok) >= 3 and tok not in {"cách", "như", "thế", "nào", "cho", "của", "với", "trên", "khi", "sao", "nên", "không"}
    }
    overlapping: list[str] = []
    for p in projects:
        proj_blob = f"{p['slug'].replace('_', ' ')} {p['pillar_label']}".lower()
        script_short = _extract_first_lines(projects_dir / p["slug"] / "script_short_vi.txt", 400).lower()
        script_long = _extract_first_lines(projects_dir / p["slug"] / "script_vi.txt", 400).lower()
        combined = f"{proj_blob} {script_short} {script_long}"
        matched = [t for t in norm_tokens if t in combined]
        if len(matched) >= max(3, int(len(norm_tokens) * 0.65)) and norm_tokens:
            overlapping.append(p["slug"])

    recent_2_pillars = [p["pillar_key"] for p in projects[:2]]

    if tier == "OFF_PILLAR":
        verdict = "BLOCK_WHIPLASH"
        reason = "Ngoài nhóm nội dung hiện tại. Kiểm tra nhu cầu thực tế trước khi mở rộng."
    elif tier == "BRIDGE":
        verdict = "HOLD_OR_BRIDGE_ONLY"
        reason = "Có thể thử góc liên quan đến pin, cảm biến hoặc Wi-Fi."
    elif tier == "CORE":
        if overlapping:
            verdict = "WARN_OVERLAP"
            reason = f"Đúng trụ cột '{pillar_label}' nhưng trùng từ khóa cao với dự án cũ: {', '.join(overlapping[:3])}. Cần bẻ sang góc đau ví / thói quen hoàn toàn khác."
        elif recent_2_pillars and all(pk == pillar_key for pk in recent_2_pillars):
            verdict = "WARN_ROTATE_PILLAR"
            reason = f"2 dự án gần nhất đã thuộc nhánh '{pillar_label}'. Nên ưu tiên nhánh đang trống lâu hơn để tránh nhàm feed."
        else:
            verdict = "GO_CORE_PROBE"
            reason = f"Phù hợp nhóm {pillar_label}. Kiểm tra nguồn và thử Short độc lập."
    else:
        verdict = "NEEDS_HARDWARE_ANGLE"
        reason = "Chưa nhận diện rõ thiết bị thuộc 4 trụ cột Điện - Di động - Wi-Fi - Xe điện. Nêu rõ thiết bị hoặc vấn đề cụ thể."

    return {
        "topic": topic_query,
        "verdict": verdict,
        "tier": tier,
        "pillar_key": pillar_key,
        "pillar_label": pillar_label,
        "overlapping_projects": overlapping,
        "reason": reason,
        "recommended_alternatives": archive["recommended_next_pillars"][:2],
    }


def format_markdown_report(
    archive_data: dict[str, Any] | None = None,
    csv_data: dict[str, Any] | None = None,
    topic_eval: dict[str, Any] | None = None,
) -> str:
    out: list[str] = ["# Báo Cáo Chiến Lược Kênh — Vắt Chanh Công Nghệ"]

    if topic_eval is not None:
        out.append("\n## Thẩm Định Chủ Đề Đề Xuất")
        out.append(f"- **Chủ đề**: `{topic_eval['topic']}`")
        out.append(f"- **Kết luận**: **{topic_eval['verdict']}** ({topic_eval['pillar_label']})")
        out.append(f"- **Phân tích**: {topic_eval['reason']}")
        if topic_eval["recommended_alternatives"]:
            alts = ", ".join(f"{x['label']} ({x['projects_ago']})" for x in topic_eval["recommended_alternatives"])
            out.append(f"- **Nhánh ít xuất hiện gần đây**: {alts}")

    if csv_data is not None:
        out.append("\n## Phân Tích Dữ Liệu CSV YouTube Studio")
        if "error" in csv_data:
            out.append(f"- Lỗi CSV: {csv_data['error']}")
        else:
            def display(n):
                return "—" if n is None else str(n)
            out.append(
                f"- **Tổng hợp** · {csv_data['total_videos']} video | {csv_data['total_views']:,} lượt xem | "
                f"{csv_data['total_watch_hours']} giờ xem | {csv_data['total_subs']} đăng ký | "
                f"Tỷ lệ chuyển đổi (%) {display(csv_data['sub_conversion_pct'])}"
            )
            out.append(f"- Lượt xem có chủ đích (các dòng có dữ liệu) {display(csv_data['total_engaged_views'])}")
            out.append(f"- Đề xuất mở rộng {csv_data['expand_winners_count']} Short theo tiêu chí nội bộ.")
            out.extend(f"- {warning}" for warning in csv_data["warnings"])
            for v in csv_data["videos"]:
                out.append(f"- [{v['verdict']}] {v['title']} · đăng {v['published_at'] or '—'} · chốt {v['as_of'] or '—'}"
                           f" · lượt xem {display(v['views'])} · có chủ đích {display(v['engaged_views'])}"
                           f" · APV (%) {display(v['apv_pct'])} · ở lại (%) {display(v['viewed_pct'])}"
                           f" · CTR (%) {display(v['ctr_pct'])} · {v['action']}")
                if "delta" in v:
                    out.append(f"  - So với {v['previous_at']} · " + " / ".join(
                        f"{k} {n:+}" for k, n in v['delta'].items()))

    if archive_data is not None:
        out.append(f"\n## Kiểm Toán Kho Dự Án (`{len(archive_data['projects'])}` dự án)")
        if archive_data["channel_alerts"]:
            out.append("### Cảnh Báo Cấp Kênh")
            for alert in archive_data["channel_alerts"]:
                out.append(f"- {alert}")
        if archive_data["recommended_next_pillars"]:
            out.append("\n### Thứ Tự Ưu Tiên Nhánh Chủ Đề Tiếp Theo")
            for idx, item in enumerate(archive_data["recommended_next_pillars"], 1):
                out.append(f"{idx}. **{item['label']}** (`{item['pillar_key']}`) — {item['projects_ago']}")

        out.append("\n### Theo ngày sửa dự án trên máy, không xác định lịch đăng")
        for p in archive_data["projects"][:10]:
            short_durs = ", ".join(f"{s['duration_sec']}s" for s in p["shorts"] if s["duration_sec"] is not None) or "chưa đo"
            out.append(
                f"- **`{p['slug']}`** ({p['updated_date']}) | `{p['mode']}` | `{p['tier']}`: {p['pillar_label']} | Shorts: `{len(p['shorts'])}` ({short_durs})"
            )
            for r in p["risks"][:4]:
                out.append(f"  - Rủi ro: {r}")

    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kiểm toán chiến lược kênh YouTube & dự án V4.")
    parser.add_argument("--projects-dir", type=Path, default=DEFAULT_PROJECTS_DIR, help="Đường dẫn thư mục projects/")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE_PATH, help="Đường dẫn channel_profile.json")
    parser.add_argument("--project", type=str, default=None, help="Chỉ kiểm toán 1 slug dự án cụ thể")
    parser.add_argument("--csv", type=Path, default=None, help="Đường dẫn file Table data.csv xuất từ YouTube Studio")
    parser.add_argument("--check-topic", type=str, default=None, help="Chấm điểm 1 ý tưởng chủ đề trước khi sản xuất")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON")
    parser.add_argument("--as-of", help="Mốc chốt CSV dạng ISO, mặc định lấy cột As of.")
    parser.add_argument("--history", type=Path, help="Lưu và so sánh các mốc trong SQLite.")
    args = parser.parse_args(argv)

    profile = load_channel_profile(args.profile)
    archive_res = None
    csv_res = None
    topic_res = None

    if args.check_topic:
        topic_res = evaluate_topic_proposal(args.check_topic, args.projects_dir, profile)
    if args.csv:
        csv_res = parse_youtube_csv(args.csv, profile, as_of=args.as_of)
        if args.history:
            track_snapshots(csv_res, args.history)
    if args.project or not (args.check_topic or args.csv):
        archive_res = audit_projects_archive(args.projects_dir, profile, only_project=args.project)

    if args.json:
        payload = {
            "topic_evaluation": topic_res,
            "csv_analysis": csv_res,
            "archive_audit": archive_res,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_markdown_report(archive_res, csv_res, topic_res))
    return 1 if csv_res and "error" in csv_res else 0


if __name__ == "__main__":
    raise SystemExit(main())
