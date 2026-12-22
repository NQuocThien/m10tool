import os
import imageio_ffmpeg

# Project Information
CHANNEL_NAME_VI = "Vắt Chanh Công Nghệ"
SLOGAN_VI = "Vắt sạch thông số, giữ lại cách dùng."

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECTS_DIR = os.path.join(BASE_DIR, "projects")
RESOURCES_DIR = os.path.join(BASE_DIR, "resources")
FFMPEG_PATH = imageio_ffmpeg.get_ffmpeg_exe()

# Intro & BGM paths
INTRO_VI_PATH = os.path.join(RESOURCES_DIR, "intro_vi.mp4")
GLOBAL_INTRO_PATH = os.path.join(BASE_DIR, "intro.mp4")
BGM_VI_PATH = os.path.join(RESOURCES_DIR, "bgm_vi.mp3")
GLOBAL_BGM_PATH = os.path.join(RESOURCES_DIR, "bgm.mp3")
DEFAULT_BGM_VOLUME = 0.08
SCENE_TAIL_PAD_SEC = 0.18

# Video Settings
DEFAULT_FPS = 25
DEFAULT_RESOLUTION = (1920, 1080)
DEFAULT_MAX_ZOOM = 1.10  # Dynamic 10% Ken Burns motion for static 2D scenes

# Shared with the standalone channel auditor.
from .standards import (
    SHORT_MAX_DURATION_SEC, SHORT_IDEAL_MAX_SCENES, SHORT_HOOK_BANNER_SEC,
    SHORT_WORDS_PER_CAPTION, SHORT_VOICE_SPEED, SHORT_TAIL_SEC, SHORT_CAPTION_Y,
)

HIGHLIGHT_UNITS = {
    "triệu", "tỷ", "ngàn", "nghìn", "trăm", "năm", "tháng", "tuần", "ngày",
    "tiếng", "giờ", "phút", "giây", "lần", "bộ", "cây", "ký", "mét", "vạch",
    "chu", "kỳ", "lõi", "lít", "gram", "kg", "km", "cm", "mm", "w", "kw", "v",
    "oát", "vôn", "ampe", "độ", "inch", "lượt", "vòng", "%",
}

HIGHLIGHT_KEYWORDS = {
    "lfp", "ncm", "bms", "ip67", "ip68", "graphene", "lithium", "lithium-ion",
    "silicon-carbon", "sulfide", "gan", "pd", "pps", "qc", "usb-c", "type-c",
    "magsafe", "qi2", "oled", "amoled", "pwm", "ltpo", "hz", "wifi", "wi-fi",
    "5ghz", "2.4ghz", "6ghz", "mesh", "modem", "router", "mbps", "gbps", "dbm",
    "nvme", "ssd", "tbw", "anc", "eco", "sport", "km/h", "wh/kg", "kwh", "wh",
    "mah", "ah", "mpa", "psi", "ppm", "tds", "usd", "220v", "lab", "ro",
}

# Audio / TTS Settings
GEMINI_TTS_MODEL = "gemini-3.8-flash-tts"
GEMINI_TTS_FALLBACK_MODELS = [
    "gemini-3.8-flash-tts",
    "gemini-3.8-flash-lite-tts",
    "gemini-3.1-flash-tts-preview",
    "gemini-2.5-flash-preview-tts",
    "gemini-2.5-pro-preview-tts",
]
GEMINI_STYLE_VI = (
    "Authoritative, crisp Northern Vietnamese male tech documentary narrator. "
    "Rich medium-low voice, deliberate punchy emphasis on key words, studio mic presence."
)
GEMINI_BRISK_STYLE_VI = (
    "Engaging, conversational Northern Vietnamese male tech explainer in his late 20s to early 30s. "
    "Smooth resonant medium-low voice, brisk natural pace with punchy emphasis on key words "
    "and strategic pauses after hooks and questions, studio mic clarity."
)

DEFAULT_VOICE = "gemini:voice_5mxlq1k9luls"

VOICES_VI = [
    ("Tech Baritone · V3 (Mặc định) · Gemini 3.8", DEFAULT_VOICE),
    ("Gemini 3.8 - Tech Brisk North", "gemini:voice_zy1ot17q8sye"),
    ("Gemini 3.8 - Tech Fast (Trẻ trung, dứt khoát)", "gemini:voice_g38ftts_3c699d99b1a345a4a2db994baed44e86"),
    ("Gemini 3.8 - Training 6 (Bản địa VI, nhanh rõ)", "gemini:vi-vn-training-6"),
    ("Gemini 3.8 - Advisor 2 (Bản địa VI, podcast)", "gemini:vi-vn-advisor-2"),
    ("Gemini 3.8 - Charon (Nam, thông tin, rõ ràng)", "gemini:Charon"),
    ("Gemini 3.8 - Sulafat (Nữ, ấm áp, tự nhiên)", "gemini:Sulafat"),
    ("Edge TTS - Nam Minh (Cũ)", "vi-VN-NamMinhNeural"),
    ("Edge TTS - Hoài My (Cũ)", "vi-VN-HoaiMyNeural"),
]

# Subtitle Styling (Compact, bold, high-contrast bottom-aligned)
DEFAULT_SUB_STYLE = (
    "FontName=Segoe UI,FontSize=16,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
    "BorderStyle=1,Outline=1.6,Shadow=0.8,"
    "MarginV=28,Bold=1,Alignment=2"
)

# Outro templates
OUTRO_SCRIPT_VI = "Vắt sạch thông số, giữ lại cách dùng. Đăng ký kênh để không bỏ lỡ video tiếp theo!"
