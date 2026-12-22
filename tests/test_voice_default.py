"""Offline checks for the approved Tech Baritone V3 preset."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import config, tts, tts_cache


class TestVoiceDefault(unittest.TestCase):
    def test_matches_approved_v3_recording_profile(self):
        voice = "gemini:voice_5mxlq1k9luls"
        self.assertEqual(config.DEFAULT_VOICE, voice)
        self.assertEqual(config.VOICES_VI[0][1], voice)
        # The original Wi-Fi Short's first line and recorded cache key.
        text = "Cứ đúng 8 giờ tối vào phòng ngủ là Wi-Fi quay vòng dù gói mạng vẫn mạnh!"
        self.assertEqual(tts.preview_key(tts.normalize_for_tts(text), voice), "af96d13ee3d40f2a")

    def test_preview_and_render_use_same_voice_and_style(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(tts, "_create_fast_genai_client"), \
                patch.object(tts, "_synthesize_line_gemini") as preview:
            tts.synthesize_preview("Chanh", str(Path(folder)/"sample.mp3"))
            name, style = preview.call_args.args[4:6]
            self.assertEqual(name, "voice_5mxlq1k9luls")
            self.assertEqual(style, config.GEMINI_STYLE_VI)
            script = Path(folder)/"script_vi.txt"
            script.write_text("Chanh", encoding="utf-8")
            def synth(client, items, total, voice, narration, exhausted, batch_size):
                self.assertEqual((voice, narration), (name, style))
                Path(items[0][2]).write_bytes(b"test")
            with patch.object(tts, "_synthesize_batch_gemini", synth), patch.object(tts, "_join_voiceover"):
                tts.generate_audio(script, folder)
            self.assertEqual(tts_cache.read_cached_voice(folder), config.DEFAULT_VOICE)

    def test_non_default_and_custom_style(self):
        self.assertEqual(tts._resolve_gemini_style(None, "gemini:voice_zy1ot17q8sye"),
                         config.GEMINI_BRISK_STYLE_VI)
        self.assertEqual(tts._resolve_gemini_style("test"), "test")
