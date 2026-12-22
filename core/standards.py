"""Shared V4 editorial targets. Keep importable without the render stack."""
SHORT_TARGET_MIN = 24
SHORT_TARGET_MAX = 34
SHORT_MAX_DURATION_SEC = 38
SHORT_IDEAL_MAX_SCENES = 7
SHORT_HOOK_BANNER_SEC = 3.2
SHORT_WORDS_PER_CAPTION = 5
SHORT_VOICE_SPEED = 1.04
SHORT_TAIL_SEC = 0.35
SHORT_CAPTION_Y = 1205
SHORT_TITLE_MAX = 65


def duration_warning(seconds):
    if seconds is None:
        return "Chưa đo được thời lượng."
    if seconds >= SHORT_MAX_DURATION_SEC:
        return f"Dài {seconds:.2f}s, nên rút xuống dưới {SHORT_MAX_DURATION_SEC}s."
    if not SHORT_TARGET_MIN <= seconds <= SHORT_TARGET_MAX:
        return f"{seconds:.2f}s nằm ngoài mục tiêu {SHORT_TARGET_MIN}–{SHORT_TARGET_MAX}s."
    return ""
