"""Run a single previously approved Publisher job, without the Studio GUI."""
import argparse
from datetime import datetime
import time
import webbrowser

from core.youtube_publisher import Jobs, VN, connect, video_id


def run(channel, vid, start, end, preview=False):
    db = Jobs()
    if not preview:
        delay = (start - datetime.now(VN)).total_seconds()
        if delay > 90 or datetime.now(VN) >= end:
            return 2
        if delay > 0:
            time.sleep(delay)
    yt, actual, _ = connect()
    if actual != channel:
        return 3
    while preview or start <= datetime.now(VN) < end:
        row = next((r for r in db.rows(channel) if r["vid"] == vid), None)
        if not row or row["state"] not in ("waiting", "sending", "posted"):
            return 4
        if preview:
            from core.youtube_publisher import owned
            status = owned(yt, channel, vid)["status"]
            print(vid, row["state"], status["privacyStatus"], status.get("publishAt"))
            return 0
        if row["state"] == "posted":
            return 0
        try:
            link = db.check(yt, channel, row)
        except Exception as error:
            print(type(error).__name__, flush=True)
            time.sleep(30)
            continue
        if link:
            webbrowser.open(link)
            return 0
        time.sleep(5 if (datetime.now(VN)-start).total_seconds() < 120 else 30)
    return 5


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("channel")
    parser.add_argument("vid", type=video_id)
    parser.add_argument("start", type=datetime.fromisoformat)
    parser.add_argument("end", type=datetime.fromisoformat)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    raise SystemExit(run(**vars(args)))
