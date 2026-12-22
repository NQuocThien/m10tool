"""Real FFmpeg smoke test, offline fixtures only. No TTS quotas or original media."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import make_video
from core.config import FFMPEG_PATH
from core.duration import movie_seconds, media_seconds
from core.tts import generate_audio
from core.media_plan import plan_media

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/shorts-maker/scripts"))
import build_shorts


class RenderV4(unittest.TestCase):
    def test_failed_synthesis_preserves_cache(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            script = folder / "script_vi.txt"
            script.write_text("Lời mới.", encoding="utf-8")
            take = folder / "01_voice.mp3"
            take.write_bytes(b"original")
            with patch("core.tts._create_fast_genai_client", side_effect=RuntimeError("offline")):
                with self.assertRaisesRegex(RuntimeError, "offline"):
                    generate_audio(script, folder, force=True, voice="gemini:demo")
            self.assertEqual(take.read_bytes(), b"original")
            self.assertFalse((folder / "tts_manifest.json").exists())

    def test_offline_both_formats(self):
        with tempfile.TemporaryDirectory() as root, patch.object(make_video, "PROJECTS_DIR", root):
            p = Path(root) / "smoke"
            make_video.cmd_new_project("smoke", True, "test")
            short = p / "shorts_config_vi.json"
            cfg = json.loads(short.read_text(encoding="utf-8"))
            cfg[0].update(scenes=[1, 2], title_line2="So sánh cùng thiết bị")
            short.write_text(json.dumps(cfg), encoding="utf-8")
            data = json.loads((p/"studio_v4.json").read_text(encoding="utf-8"))
            # A phone recording is shorter than the narration and also leads the 16:9 edit.
            for mode, suffix, aspect in (("short", "short_vi", "360x640"), ("long", "vi", "360x640")):
                clip = p / "footage" / (mode + ".mp4")
                subprocess.run([FFMPEG_PATH, "-v", "error", "-f", "lavfi", "-i",
                                f"testsrc2=size={aspect}:rate=25:duration=0.8", "-c:v", "libx264", str(clip)], check=True)
                (p / f"script_{suffix}.txt").write_text(
                    "01. Cùng thử hai cách đặt thiết bị ở cùng một vị trí.\n02. Đây là biểu đồ ví dụ.\n", encoding="utf-8")
                aud = p / f"audio_{suffix}"
                aud.mkdir()
                for idx in (1, 2):
                    subprocess.run([FFMPEG_PATH, "-v", "error", "-f", "lavfi", "-i",
                                    "sine=frequency=200:duration=1.2", str(aud/f"{idx:02d}_voice.mp3")], check=True)
                data[mode] = {"1": {"type": "real", "file": f"footage/{clip.name}", "start": .2},
                              "2": {"type": "chart", "title": "Tốc độ truyền", "unit": "Mbps",
                                    "source": "Dữ liệu minh họa", "values": {"Vị trí A": 40, "Vị trí B": 70}}}
            (p/"studio_v4.json").write_text(json.dumps(data), encoding="utf-8")
            media, _ = plan_media(p, "short", p/"video_short_vi", 2, p)
            self.assertTrue(Path(media[1]).is_file())
            with patch("core.tts._create_fast_genai_client", side_effect=AssertionError("unexpected TTS")):
                with patch.object(sys, "argv", ["build_shorts.py", str(p), "--review"]):
                    build_shorts.main()
                self.assertTrue((p/"review_short.html").is_file())
                self.assertFalse((p/"shorts_vi").exists())
                with patch.object(sys, "argv", ["build_shorts.py", str(p)]):
                    build_shorts.main()
                make_video.build_video_for_project(str(p), thumb_top="ĐO THỬ", thumb_bottom="HAI VỊ TRÍ")
            for folder in ("audio_short_vi", "audio_vi"):
                self.assertAlmostEqual(media_seconds(p/folder/"full_voiceover.mp3"), 2.4, delta=.12)
            for file in [p/"shorts_vi/short_01_smoke.mp4", p/"smoke_vi.mp4"]:
                from make_shorts import probe_media_dimensions
                expected = (1920, 1080) if file.parent == p else (1080, 1920)
                self.assertEqual(probe_media_dimensions(str(file)), expected)
                self.assertGreater(movie_seconds(file), 2)
                self.assertLess(movie_seconds(file), 4)
                subprocess.run([FFMPEG_PATH, "-v", "error", "-xerror", "-i", str(file), "-map", "0:a",
                                "-map", "0:v", "-f", "null", "-"], check=True)
            for file in ("shorts_vi/short_01_smoke.srt", "shorts_vi/short_01_smoke_thumb.jpg",
                         "shorts_vi/short_01_smoke_dang_bai.txt", "subtitles_vi.srt", "thumbnail_vi.jpg"):
                self.assertGreater((p/file).stat().st_size, 0)
