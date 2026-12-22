"""Regression tests for V4 editorial tools, timing, media planning and Studio CSV."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sqlite3
import struct
import sys
import unittest

from core.duration import media_seconds, movie_seconds
from core.analytics import track_snapshots, timestamp
from core.editorial import (credit_issues, read_lines, sanitize_prompt, seed_editorial,
                            script_issues, source_rows, TEMPLATES)
from core.media_plan import plan_media, scene_settings
from core.review import inspect_text, review
from core.speech_timing import align, save_words, word_splits
from core.standards import duration_warning
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/youtube-strategist/scripts"))
import audit_channel as audit


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name)

    def write(self, name, content):
        path = self.p / name
        path.write_text(content, encoding="utf-8")
        return path


class TestChannel(Workspace):
    def parse(self, rows, at="2026-01-04T16:00+07:00"):
        header = "Video ID;Video title;Content type;Publish time;Duration;Views;Engaged views;Average percentage viewed (%)\n"
        path = self.write("data.csv", header + rows)
        return audit.parse_youtube_csv(path, as_of=at)

    def test_no_apv_is_not_a_winner(self):
        report = self.parse("vid;A;Shorts;2026-01-01;31;2100;1100;\n")
        self.assertEqual(report["expand_winners_count"], 0)
        self.assertEqual(report["videos"][0]["verdict"], "MISSING_METRICS")

    def test_real_time_boundary(self):
        r = self.parse("a;A;Shorts;2026-01-02T09:00Z;00:31;2.000;1.501;75,0%\n"
                       "b;B;Shorts;2026-01-02T09:00:01Z;32;3400;2100;104\n"
                       "c;C;Shorts;;31;8000;1234;90\n"
                       "d;D;Shorts;2026-01-02;31;2500;1530;80\n"
                       "e;E;Shorts;2026-01-06;31;8000;1800;79\n")
        by_id = {v["content_id"]: v["verdict"] for v in r["videos"]}
        self.assertEqual(by_id, {"a": "EXPAND_TO_LONG_16x9", "b": "WAIT_48H",
                                 "c": "MISSING_DATE", "d": "WAIT_48H", "e": "INVALID_DATE"})
        self.assertEqual(r["total_engaged_views"], 8165)

    def test_as_of_required(self):
        self.assertEqual(self.parse("v;A;Shorts;2026-01-01;31;5000;4000;88", None)["expand_winners_count"], 0)
        self.assertEqual(timestamp("10 thg 12, 2026").month, 12)
        with self.assertRaises(ValueError):
            self.parse("", "tomorrow")

    def test_unknown_format_is_not_inferred_from_runtime_alone(self):
        r = self.parse("a;A;;2026-01-01;30;5300;3800;95\nb;B;Video;2026-01-01;30;5200;3456;90")
        self.assertEqual([v["format"] for v in r["videos"]], ["UNKNOWN", "LONG"])

    def test_history_by_id_and_time(self):
        db = self.p / "history.sqlite"
        r = self.parse("a;A;Shorts;2026-01-01;30;3000;1800;77")
        track_snapshots(r, db)
        again = self.parse("a;Renamed;Shorts;2026-01-01;30;4000;2150;78", "2026-01-05")
        track_snapshots(again, db)
        self.assertEqual(again["videos"][0]["delta"]["engaged_views"], 350)
        track_snapshots(again, db)
        dbh = sqlite3.connect(db)
        try:
            self.assertEqual(dbh.execute("SELECT count(*) FROM snapshots").fetchone()[0], 2)
        finally:
            dbh.close()

    def test_no_publish_claims_from_file_dates(self):
        for name in ("a","b"):
            (self.p/name).mkdir()
            self.write(f"{name}/script_short_vi.txt", "01. Pin điện thoại.")
        report = audit.audit_projects_archive(self.p)
        self.assertNotIn("UPLOAD_BURST", str(report))


class TestChecks(Workspace):
    def test_mp4_v0_v1_and_malformed(self):
        def box(name, body):
            return struct.pack(">I4s", 8+len(body), name) + body
        for version, fmt, padding in ((0, ">II", 11), (1, ">IQ", 19)):
            data = bytes([version]) + bytes(padding) + struct.pack(fmt, 1000, 34448)
            path = self.p / "clip.mp4"
            path.write_bytes(box(b"mdat", b"") + box(b"moov", box(b"mvhd", data)))
            self.assertEqual(media_seconds(path), 34.448)
            path.write_bytes(path.read_bytes()[:-1])
            self.assertIsNone(movie_seconds(path))

    def test_limits(self):
        self.assertFalse(duration_warning(34))
        self.assertIn("mục tiêu", duration_warning(34.45))
        self.assertIn("dưới", duration_warning(38))
        self.assertTrue(duration_warning(None))

    def test_sources_validate_exact_text_and_local_evidence(self):
        self.write("script_short_vi.txt", "01. Đo được 50 Mbps.\n02. 10.000 mAh là gì?")
        seed_editorial(self.p)
        self.write("sources.md", "| short:01 | Đo được 50 Mbps. | evidence/test.txt | Máy A | 2026-01-01 |\n")
        self.assertFalse(source_rows(self.p, "short"))
        self.write("evidence/test.txt", "50 Mbps")
        self.assertFalse(script_issues(self.p, "short", ["Đo được 50 Mbps."]))
        self.assertIn("SOURCE 01", str(script_issues(self.p, "short", ["Đo được 55 Mbps."])))
        self.assertFalse(source_rows(self.p, "long"))
        self.assertEqual(read_lines(self.p/"script_short_vi.txt")[1], "10.000 mAh là gì?")

    def test_template_init_is_idempotent(self):
        self.assertEqual(len(TEMPLATES), 5)
        self.write("sources.md", "Ghi chú cũ")
        seed_editorial(self.p, "guide")
        seed_editorial(self.p, "compare")
        self.assertEqual(json.loads((self.p/"studio_v4.json").read_text(encoding="utf-8"))["template"], "guide")
        self.assertEqual((self.p/"sources.md").read_text(encoding="utf-8"), "Ghi chú cũ")

    def test_script_preserves_numbers(self):
        self.write("script_vi.txt", "5-10 phút\n12:30 hôm nay\n03. 4.5 W\n04_ Cảnh cuối")
        self.assertEqual(read_lines(self.p/"script_vi.txt"),
                         ["5-10 phút", "12:30 hôm nay", "4.5 W", "Cảnh cuối"])

    def test_replaced_track_is_flagged(self):
        from core.editorial import fingerprint
        self.write("bgm_vi.mp3", "demo")
        self.write("CREDITS.md", "| `bgm_vi.mp3` | BGM | X | Y | 2025-01-01 |")
        self.write("assets.sha256", fingerprint(self.p/"bgm_vi.mp3") + "  bgm_vi.mp3\n")
        self.assertFalse(credit_issues(self.p, "long"))
        self.write("bgm_vi.mp3", "other")
        self.assertIn("ASSET", str(credit_issues(self.p, "long")))

    def test_prompt_and_ocr(self):
        self.assertEqual(sanitize_prompt("cream #FAF7F2 --ar 9:16"), "cream warm cream --ar 9:16")
        self.assertIn("Mã màu", inspect_text("FAF7F2 7CB342"))
        self.assertTrue(inspect_text("500 30 30 540"))
        self.assertFalse(inspect_text(""))

    def test_report_flags_rights_and_escapes_content(self):
        self.write("bgm_shorts.mp3", "example")
        self.assertTrue(credit_issues(self.p, "short"))
        self.write("CREDITS.md", "| bgm_shorts.mp3 | Test | X | Y | 2025-01-01 |".replace("bgm_shorts.mp3", chr(96)+"bgm_shorts.mp3"+chr(96)))
        self.assertFalse(credit_issues(self.p, "short"))
        dest = self.p/"review.html"
        with self.assertRaises(ValueError):
            review(self.p, "short", ["<script>alert(1)</script>"], [], {}, report=dest, strict=True)
        self.assertNotIn("<script>", dest.read_text(encoding="utf-8"))

    def test_chart_and_real_override(self):
        seed_editorial(self.p)
        Image.new("RGB", (400, 300)).save(self.p/"footage/thu.png")
        spec = {"version":4,"short":{"01":{"type":"real","file":"footage/thu.png"},
                     "2":{"type":"chart","values":{"A":20,"B":5},"title":"Đo thử",
                          "unit":"Mbps","source":"Ví dụ"}}}
        self.write("studio_v4.json", json.dumps(spec))
        paths, _ = plan_media(self.p,"short",self.p/"video_short_vi",2,self.p)
        self.assertEqual(Path(paths[0]).name, "thu.png")
        with Image.open(paths[1]) as img:
            self.assertEqual(img.size,(1080,1920))
        spec["short"]["2"]["values"]["A"] = -1
        self.write("studio_v4.json",json.dumps(spec))
        with self.assertRaises(ValueError):
            plan_media(self.p,"short",self.p/"video_short_vi",2,self.p)

    def test_bad_media_is_rejected_without_renaming(self):
        folder = self.p/"media"
        folder.mkdir()
        self.write("media/01_a.png","a")
        self.write("media/01_b.png","b")
        with self.assertRaises(ValueError):
            plan_media(self.p,"short",folder,2,self.p)
        self.assertEqual(sorted(f.name for f in folder.iterdir()),["01_a.png","01_b.png"])
        self.write("studio_v4.json",'{"version":4,"short":{"1":{"caption_y":1844}}}')
        with self.assertRaises(ValueError):
            scene_settings(self.p, "short", 2)

    def test_word_offsets_and_stale_audio(self):
        a = self.write("test.mp3", "audio1")
        save_words(a, [{"text":"Thử","start":.2}, {"text":"lại","start":1.24}])
        self.assertAlmostEqual(word_splits(a, ["Thử","lại"], 1.04)[0], 1)
        self.assertEqual(word_splits(a, ["Thử","lại"]), [1.24])
        self.write("test.mp3", "audio2")
        self.assertFalse(word_splits(a, ["Thử","lại"]))

    def test_alignment_is_contiguous(self):
        cues = [{"start":0, "text":"a"}, {"text":"b"}, {"text":"c", "end":2}]
        with patch("core.speech_timing.speech_splits",return_value=[.7,.7]):
            out = align(cues,"missing.mp3",2)
        self.assertEqual(out[0]["end"],.7)
        self.assertEqual(out[1]["start"],.7)
        self.assertGreater(out[1]["end"],.7)
        self.assertEqual(out[2]["start"],out[1]["end"])
