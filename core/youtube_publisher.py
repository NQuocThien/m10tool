"""YouTube publisher for Studio V4. No login, network or posting on import."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
from urllib.parse import urlparse, parse_qs

VN = timezone(timedelta(hours=7))
STORE = Path(os.getenv("LOCALAPPDATA", Path.home())) / "VatChanhStudio" / "publisher.sqlite"
VAULT = "VatChanhStudio.YouTube.V4"
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]


def connect(client=None):
    """Use Windows Credential Manager, never store refresh tokens in the repo."""
    import keyring
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    if client:
        raw = json.loads(Path(client).read_text(encoding="utf-8-sig"))
        installed = raw.get("installed", {})
        if (installed.get("auth_uri") not in ("https://accounts.google.com/o/oauth2/auth",
                                             "https://accounts.google.com/o/oauth2/v2/auth")
                or installed.get("token_uri") != "https://oauth2.googleapis.com/token"):
            raise ValueError("Chọn JSON OAuth Desktop app từ Google Cloud.")
        flow = InstalledAppFlow.from_client_config(raw, SCOPES, autogenerate_code_verifier=True)
        creds = flow.run_local_server(host="127.0.0.1", port=0, prompt="consent",
                                      authorization_prompt_message="", timeout_seconds=240)
        if not creds.refresh_token:
            raise ValueError("Google chưa cấp quyền ngoại tuyến. Kết nối lại.")
    else:
        saved = keyring.get_password(VAULT, "oauth")
        if not saved:
            raise ValueError("Chọn Kết nối Google trước.")
        creds = Credentials.from_authorized_user_info(json.loads(saved), SCOPES)
    yt = build("youtube", "v3", credentials=creds, static_discovery=True)
    rows = yt.channels().list(part="id,snippet", mine=True).execute().get("items", [])
    if len(rows) != 1:
        raise ValueError("Cần chọn đúng một kênh YouTube trong cửa sổ Google.")
    if client:
        keyring.set_password(VAULT, "oauth", creds.to_json(strip=["token", "id_token"]))
    return yt, rows[0]["id"], rows[0]["snippet"]["title"]


def video_id(value):
    s = value.strip()
    u = urlparse(s)
    if u.hostname in ("www.youtube.com", "youtube.com", "m.youtube.com", "studio.youtube.com"):
        s = parse_qs(u.query).get("v", [""])[0] or next(iter(u.path.split("/")[2:]), "")
    elif u.hostname == "youtu.be":
        s = u.path.strip("/")
    if not re.fullmatch(r"[\w-]{11}", s, re.ASCII):
        raise ValueError("Nhập URL YouTube hoặc ID video 11 ký tự.")
    return s


def draft(file):
    path = Path(file)
    if not path.is_file() or path.suffix.lower() != ".mp4" or not path.stat().st_size:
        raise ValueError("Chọn MP4 thành phẩm.")
    config = path.parent.parent / "shorts_config_vi.json"
    if path.parent.name != "shorts_vi" or not config.exists():
        return "", "", ""
    configs = json.loads(config.read_text(encoding="utf-8-sig"))
    choices = [c for c in configs if c["id"] == path.stem]
    if not choices and len(configs) == 1:
        choices = configs
    if len(choices) != 1:
        return "", "", ""
    c = choices[0]
    return c["yt_titles"][0], c["yt_description"], c["yt_pinned_comment"]


def metadata(title, description, privacy, schedule, kids, synthetic):
    title = title.strip()
    if not 1 <= len(title) <= 100 or len(description.encode()) > 5000 or any(
            x in title+description for x in "<>"):
        raise ValueError("Kiểm tra tiêu đề (1–100 ký tự), mô tả (≤5000 byte) và dấu < >.")
    if privacy not in ("public", "private", "unlisted", "schedule"):
        raise ValueError("Chọn chế độ đăng.")
    if not isinstance(kids, bool) or not isinstance(synthetic, bool):
        raise ValueError("Chọn đối tượng và khai báo nội dung tổng hợp.")
    state = dict(privacyStatus=privacy, selfDeclaredMadeForKids=kids,
                 containsSyntheticMedia=synthetic)
    if privacy == "schedule":
        try:
            when = datetime.strptime(schedule.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=VN)
        except ValueError:
            raise ValueError("Lịch giờ Việt Nam theo dạng YYYY-MM-DD HH:MM.") from None
        if when <= datetime.now(VN):
            raise ValueError("Giờ đăng phải ở tương lai.")
        state.update(privacyStatus="private", publishAt=when.isoformat())
    elif schedule.strip():
        raise ValueError("Chọn Hẹn giờ hoặc xóa giờ đăng.")
    return dict(snippet=dict(title=title, description=description, categoryId="28"), status=state)


def comment_link(vid, cid):
    return f"https://www.youtube.com/watch?v={vid}&lc={cid}"


def comments(yt, vid, pages=1):
    token = None
    for _ in range(pages):
        result = yt.commentThreads().list(part="snippet", videoId=vid, order="time",
                    maxResults=100, textFormat="plainText", pageToken=token).execute()
        for thread in result.get("items", []):
            top = thread["snippet"]["topLevelComment"]
            s = top["snippet"]
            yield (top["id"], s.get("authorChannelId", {}).get("value"),
                   s.get("textOriginal", s.get("textDisplay", "")).strip(),
                   s.get("authorDisplayName", ""))
        token = result.get("nextPageToken")
        if not token:
            return
    if pages > 1:
        raise ValueError("Quá nhiều bình luận để đối chiếu hết. Hãy kiểm tra thủ công.")


def owned(yt, channel, vid):
    rows = yt.videos().list(part="snippet,status", id=vid).execute().get("items", [])
    if not rows or rows[0]["snippet"]["channelId"] != channel:
        raise ValueError("Không tìm thấy video trên đúng kênh đã kết nối.")
    return rows[0]


class Jobs:
    def __init__(self, path=STORE):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.sql("""CREATE TABLE IF NOT EXISTS jobs(
            channel TEXT, job TEXT, vid TEXT, message TEXT, state TEXT, cid TEXT,
            PRIMARY KEY(channel,job), UNIQUE(channel,vid))""")

    def sql(self, statement, args=()):
        with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
            db.row_factory = sqlite3.Row
            cur = db.execute(statement, args)
            return cur.fetchall() if cur.description else cur.rowcount

    def rows(self, channel):
        return self.sql("SELECT * FROM jobs WHERE channel=? ORDER BY rowid DESC", (channel,))

    def reserve(self, channel, key, vid, msg):
        if len(msg.strip()) > 10000:
            raise ValueError("Bình luận quá dài.")
        try:
            self.sql("INSERT INTO jobs VALUES (?,?,?,?,?,NULL)",
                     (channel, key, vid, msg.strip(), "waiting" if vid else "uploading"))
        except sqlite3.IntegrityError:
            raise ValueError("Đã có tác vụ cho video này. Kiểm tra danh sách trước.") from None

    def track(self, yt, channel, vid, msg):
        vid = video_id(vid)
        item = owned(yt, channel, vid)
        if not msg.strip() or item["status"].get("madeForKids"):
            raise ValueError("Cần nội dung và video có thể nhận bình luận.")
        if len(msg.strip()) > 10000:
            raise ValueError("Bình luận quá dài.")
        if not self.sql("UPDATE jobs SET message=?,state='waiting' WHERE channel=? AND vid=? AND state='uploaded'",
                        (msg.strip(), channel, vid)):
            self.reserve(channel, "existing:"+vid, vid, msg)

    def upload(self, yt, channel, path, body, msg):
        from googleapiclient.http import MediaFileUpload
        if body["status"]["selfDeclaredMadeForKids"] and msg.strip():
            raise ValueError("Video dành cho trẻ em không thể nhận bình luận.")
        with open(path, "rb") as stream:
            key = hashlib.file_digest(stream, "sha256").hexdigest()
        if "publishAt" in body["status"] and datetime.fromisoformat(body["status"]["publishAt"]) <= datetime.now(VN):
            raise ValueError("Giờ hẹn đã qua. Hãy đặt lại lịch.")
        media = MediaFileUpload(str(path), mimetype="video/mp4", chunksize=8*1024*1024, resumable=True)
        try:
            self.reserve(channel, key, None, msg)
            req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
            result = None
            while result is None:
                _, result = req.next_chunk(num_retries=3)
            vid = result["id"]
            self.sql("UPDATE jobs SET vid=?,state=? WHERE channel=? AND job=?",
                     (vid, "waiting" if msg.strip() else "uploaded", channel, key))
            return vid
        finally:
            media.stream().close()

    def check(self, yt, channel, row):
        vid = row["vid"]
        if row["channel"] != channel or row["state"] not in ("waiting", "sending"):
            return
        status = owned(yt, channel, vid)["status"]
        args = (channel, vid)
        if status.get("madeForKids") or status.get("uploadStatus") in ("failed", "deleted", "rejected"):
            self.sql("UPDATE jobs SET state='blocked' WHERE channel=? AND vid=? AND state='waiting'", args)
            return
        if status["privacyStatus"] != "public" or status.get("uploadStatus") != "processed":
            return
        msg = row["message"]
        # Reconcile after interrupted writes, never auto-retry an ambiguous insert.
        cid = next((cid for cid, author, text, _ in comments(yt, vid, 10)
                    if author == channel and text == msg), None)
        if not cid:
            if row["state"] == "sending":
                return
            if not self.sql("UPDATE jobs SET state='sending' WHERE channel=? AND vid=? AND state='waiting'", args):
                return
            response = yt.commentThreads().insert(part="snippet", body={"snippet":{
                "videoId":vid, "channelId":channel,
                "topLevelComment":{"snippet":{"textOriginal":msg}}}}).execute(num_retries=0)
            cid = response["snippet"]["topLevelComment"]["id"]
        self.sql("UPDATE jobs SET state='posted',cid=? WHERE channel=? AND vid=? AND state IN ('waiting','sending')",
                 (cid, *args))
        return comment_link(vid, cid)

    def pause(self, channel, vid, paused):
        before, after = ("waiting","paused") if paused else ("paused","waiting")
        return self.sql("UPDATE jobs SET state=? WHERE channel=? AND vid=? AND state=?",
                        (after,channel,vid,before))
