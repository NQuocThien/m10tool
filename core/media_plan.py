"""Resolve numbered assets, recorded footage and charts without renaming originals."""
import json
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .editorial import project_file
from .sorter import VALID_EXTENSIONS, VIDEO_EXTENSIONS, natural_sort_key
from .standards import SHORT_CAPTION_Y


def scene_settings(project, mode, count):
    path = Path(project) / "studio_v4.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or data.get("version") != 4 or not isinstance(data.get(mode, {}), dict):
        raise ValueError(f"Sai định dạng {path.name} ({mode}).")
    scenes = {}
    for key, spec in data.get(mode, {}).items():
        if not key.isdecimal() or not 1 <= int(key) <= count or int(key) in scenes or not isinstance(spec, dict):
            raise ValueError(f"Cảnh không hợp lệ hoặc bị trùng: {mode}/{key}")
        if spec.get("type", "media") not in ("media", "real", "chart"):
            raise ValueError(f"Loại cảnh không hợp lệ: {key}")
        if spec.get("type") == "real" or "file" in spec:
            if not isinstance(spec.get("file"), str) or not spec["file"].strip():
                raise ValueError(f"Cảnh {key} cần đường dẫn file.")
        y = spec.get("caption_y", SHORT_CAPTION_Y)
        if type(y) is not int or not 450 <= y <= 1500:
            raise ValueError(f"caption_y của cảnh {key} phải từ 450 đến 1500.")
        scenes[int(key)] = spec
    return scenes


def font(size, bold=False):
    for filename in (("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(filename, size)
        except OSError:
            pass
    raise RuntimeError("Cần phông Segoe UI hoặc DejaVu Sans.")


def draw_chart(spec, output, portrait):
    """Single-scale, zero-baseline comparison. Never invent missing data."""
    values = spec.get("values")
    if not isinstance(values, dict) or not 2 <= len(values) <= 4:
        raise ValueError("Biểu đồ cần 2–4 nhãn và giá trị.")
    if any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in values.values()) or max(values.values()) == 0:
        raise ValueError("Giá trị biểu đồ phải hữu hạn, không âm và có ít nhất một số dương.")
    if not all(isinstance(spec.get(k), str) and spec[k].strip() for k in ("title", "unit", "source")):
        raise ValueError("Biểu đồ cần title, unit và source.")
    if not all(isinstance(label, str) and label.strip() for label in values):
        raise ValueError("Cột trong biểu đồ cần có tên.")
    width, height = (1080, 1920) if portrait else (1920, 1080)
    canvas = Image.new("RGB", (width, height), "#FAF7F2")
    draw = ImageDraw.Draw(canvas)
    left, right = (96, 960) if portrait else (170, 1750)
    top, bottom = (465, 1120) if portrait else (120, 865)
    def label(x, y, text, size, space, bold=False, anchor="lm"):
        while size >= 26:
            face = font(size, bold)
            if draw.textlength(text, font=face) <= space:
                draw.text((x, y), text, font=face, anchor=anchor, fill="#1C1917")
                return
            size -= 2
        raise ValueError(f"Rút ngắn nhãn biểu đồ: {text}")
    label(left, top, str(spec["title"]), 62, right-left, True)
    gap = (bottom - top - 100) / len(values)
    for i, (key, val) in enumerate(values.items()):
        y = top + 82 + i * gap
        label(left, y, key, 44, (right-left)*.6)
        label(right, y, f"{val:g} {spec['unit']}".replace(".", ","), 45,
              (right-left)*.38, True, "rm")
        draw.rounded_rectangle((left, y+33, right, y+69), 15, fill="#E6E0D6")
        if val > 0:
            end = left + (right-left)*val/max(values.values())
            draw.rounded_rectangle((left, y+33, end, y+69), min(15, (end-left)/2),
                                   fill=("#D35400", "#638D35", "#48769A", "#AE7738")[i])
    label(left, bottom, "Nguồn · " + spec["source"], 34, right-left)
    canvas.save(output)


def plan_media(project, mode, media_dir, count, workdir):
    if count < 1:
        raise ValueError("Kịch bản trống.")
    settings = scene_settings(project, mode, count)
    folder = Path(media_dir)
    files = sorted((p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in VALID_EXTENSIONS),
                   key=lambda p: natural_sort_key(p.name)) if folder.is_dir() else []
    slots = {}
    numbered = [re.match(r"^(\d+)[_-]", p.name) for p in files]
    if files and not all(numbered):
        if any(numbered) or len(files) != count:
            raise ValueError("Hãy đánh số media theo cảnh 01_, 02_… trước khi ghép.")
        slots = dict(enumerate(files, 1))
    else:
        for match, p in zip(numbered, files):
            idx = int(match[1])
            if idx < 1 or idx > count or idx in slots:
                raise ValueError(f"Số cảnh trùng hoặc ngoài kịch bản: {p.name}")
            slots[idx] = p
    for idx, spec in settings.items():
        kind = spec.get("type", "media")
        if kind == "chart":
            path = Path(workdir) / f"chart_{mode}_{idx:02}.png"
            draw_chart(spec, path, mode == "short")
            slots[idx] = path
        elif kind == "real" or "file" in spec:
            path = project_file(project, spec.get("file", ""))
            if path.suffix.lower() not in VALID_EXTENSIONS:
                raise ValueError(f"Tệp không hỗ trợ: {path.name}")
            slots[idx] = path
        if "start" in spec:
            offset = spec["start"]
            if (type(offset) not in (int, float) or not math.isfinite(offset) or offset < 0 or
                    idx not in slots or slots[idx].suffix.lower() not in VIDEO_EXTENSIONS):
                raise ValueError(f"Mốc start không hợp lệ ở cảnh {idx}.")
            from .duration import media_seconds
            if offset >= (media_seconds(slots[idx]) or 0):
                raise ValueError(f"Không có hình tại giây {offset} ở cảnh {idx}.")
    missing = sorted(set(range(1, count+1)) - set(slots))
    if missing:
        raise ValueError(f"Thiếu media cho cảnh {missing}. Dùng số cảnh gốc trong tên tệp.")
    return [str(slots[i]) for i in range(1, count+1)], settings
