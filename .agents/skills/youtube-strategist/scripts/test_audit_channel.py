#!/usr/bin/env python3
"""Unit tests for youtube-strategist/scripts/audit_channel.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import audit_channel as ac  # noqa: E402


class TestAuditChannel(unittest.TestCase):
    def setUp(self) -> None:
        self.profile = ac.load_channel_profile()

    def test_pillar_classification_core_bridge_and_off_pillar(self) -> None:
        tier1, key1, _ = ac.classify_text_pillar("Củ sạc nhanh GaN 65W PD nóng ran", self.profile)
        self.assertEqual((tier1, key1), ("CORE", "charging_cables"))

        tier2, key2, _ = ac.classify_text_pillar("Robot hút bụi tháp LiDAR và mạng Zigbee", self.profile)
        self.assertEqual((tier2, key2), ("BRIDGE", "smart_home_sensors"))

        tier3, key3, _ = ac.classify_text_pillar("Thay lõi lọc nước màng RO chỉ số TDS", self.profile)
        self.assertEqual((tier3, key3), ("OFF_PILLAR", "appliance_housework"))

    def test_single_project_retention_and_whiplash_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "ro_filter_trap_demo"
            proj.mkdir()
            (proj / "script_vi.txt").write_text("01. Lõi lọc nước màng RO bị rách.\n02. Nước chảy nhanh.\n", encoding="utf-8")
            (proj / "ro_filter_trap_demo_vi.mp4").write_bytes(b"fake_mp4")
            cfg = [
                {
                    "id": "short_01",
                    "badge": "TẬP 1/4 • LÕI THÔ",
                    "scenes": [1, 2, 3, 4, 5, 6, 7, 8],
                    "yt_titles": [
                        "Máy lọc nước 10 lõi đắt gấp đôi máy 5 lõi nhưng độ sạch giống hệt nhau! #shorts"
                    ],
                },
                {"id": "short_02", "badge": "TẬP 2/4", "scenes": [9, 10], "yt_titles": ["Ngắn #shorts"]},
                {"id": "short_03", "badge": "TẬP 3/4", "scenes": [11, 12], "yt_titles": ["Ngắn #shorts"]},
            ]
            (proj / "shorts_config_vi.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")

            res = ac.audit_single_project(proj, self.profile)
            self.assertEqual(res["tier"], "OFF_PILLAR")
            joined = "\n".join(res["risks"])
            self.assertIn("AUDIENCE_WHIPLASH", joined)
            self.assertIn("SELF_CANNIBALIZATION", joined)
            self.assertIn("SCENE_OVERLOAD", joined)
            self.assertIn("SERIES_BADGE", joined)
            self.assertIn("SPOILER_TITLE", joined)
            self.assertIn("MISSING_16x9_THUMB", joined)

    def test_parse_vietnamese_youtube_studio_csv(self) -> None:
        csv_content = (
            "Nội dung,Thời gian xuất bản video,Tiêu đề video,Thời lượng,Số lượt xem,Tỷ lệ phần trăm đã xem trung bình (%),"
            "Đã chọn xem (%),Tỷ lệ nhấp của số lượt hiển thị (%),Số người đăng ký,Thời gian xem (giờ)\n"
            "Tổng,,0,3200,78,2,72,5,5,1,12,18,5\n"
            "vid_win,2026-01-01T17:30+07:00,Củ sạc 65W giá 150K nóng bỏng tay #shorts,29,2850,\"82,4\",\"78,1\",\"7,2\",10,\"14,2\"\n"
            "vid_swipe,2026-01-01T17:30+07:00,Tập 3/4 Lõi khoáng máy lọc nước #shorts,66,18,\"36,8\",\"49,0\",\"3,1\",0,\"0,2\"\n"
            "vid_long,2026-01-01T17:30+07:00,Giải Mã Toàn Bộ 10 Lõi Lọc Nước RO Gia Đình,245,12,\"28,0\",,\"2,4\",0,\"0,5\"\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "Table data.csv"
            csv_path.write_text(csv_content, encoding="utf-8-sig")
            parsed = ac.parse_youtube_csv(csv_path, self.profile, as_of="2026-01-03T17:30+07:00")

            self.assertEqual(parsed["total_videos"], 3)
            self.assertEqual(parsed["expand_winners_count"], 1)
            by_title = {v["title"]: v for v in parsed["videos"]}
            self.assertEqual(by_title["Củ sạc 65W giá 150K nóng bỏng tay #shorts"]["verdict"], "EXPAND_TO_LONG_16x9")
            self.assertEqual(by_title["Tập 3/4 Lõi khoáng máy lọc nước #shorts"]["verdict"], "HOOK_SWIPE_FAILURE")
            self.assertEqual(by_title["Giải Mã Toàn Bộ 10 Lõi Lọc Nước RO Gia Đình"]["verdict"], "LONG_LOW_CTR")

    def test_topic_gatekeeper_verdicts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pdir = Path(tmp)
            p1 = pdir / "lfp_vs_ncm"
            p1.mkdir()
            (p1 / "script_vi.txt").write_text("So sánh pin LFP và pin NCM trên xe máy điện.", encoding="utf-8")

            p_scratch = pdir / "_cache_test"
            p_scratch.mkdir()
            (p_scratch / "script_vi.txt").write_text("Củ sạc nhanh GaN 65W giá 150K thiếu chip bảo vệ", encoding="utf-8")

            r_core = ac.evaluate_topic_proposal("Củ sạc nhanh GaN 65W giá 150K thiếu chip bảo vệ", pdir, self.profile)
            self.assertEqual(r_core["verdict"], "GO_CORE_PROBE")

            r_bridge = ac.evaluate_topic_proposal("Robot hút bụi dùng cảm biến LiDAR quét phòng tối", pdir, self.profile)
            self.assertEqual(r_bridge["verdict"], "HOLD_OR_BRIDGE_ONLY")

            r_block = ac.evaluate_topic_proposal("Cách thay lõi lọc nước màng RO tại nhà", pdir, self.profile)
            self.assertEqual(r_block["verdict"], "BLOCK_WHIPLASH")

            r_dup = ac.evaluate_topic_proposal("So sánh pin LFP và pin NCM xe máy điện", pdir, self.profile)
            self.assertEqual(r_dup["verdict"], "WARN_OVERLAP")


if __name__ == "__main__":
    unittest.main()
