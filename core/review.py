"""Offline V4 checks shared by Studio, dry runs and both renderers."""
from base64 import b64encode
from html import escape
from io import BytesIO
import asyncio
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageOps, ImageStat

from .config import FFMPEG_PATH, RESOURCES_DIR
from .duration import media_seconds
from .editorial import credit_issues, script_issues
from .sorter import VIDEO_EXTENSIONS
from .standards import SHORT_CAPTION_Y


async def _windows_ocr(folder):
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.graphics.imaging import SoftwareBitmap, BitmapPixelFormat, BitmapAlphaMode
    from winrt.windows.storage.streams import DataWriter

    engine = OcrEngine.try_create_from_user_profile_languages()
    if engine is None:
        return None
    results = {}
    for file in Path(folder).glob("*.png"):
        with Image.open(file) as img, DataWriter() as writer:
            writer.write_bytes(img.convert("RGBA").tobytes("raw", "BGRA"))
            with SoftwareBitmap(BitmapPixelFormat.BGRA8, img.width, img.height, BitmapAlphaMode.IGNORE) as bitmap:
                bitmap.copy_from_buffer(writer.detach_buffer())
                result = await engine.recognize_async(bitmap)
                results[file.stem] = result.text
    return results


def read_ocr(folder):
    if os.name != "nt":
        return None
    try:
        return asyncio.run(_windows_ocr(folder))
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        print(f"[OCR] {exc}")
        return None


def inspect_text(text):
    raw = text.upper()
    if re.search(r"(?:#[0-9A-F]{6}|FAF7F2|7CB342|F4C430|D35400|1C1917)", raw.replace(" ", "")):
        return "Mã màu lọt vào hình"
    if len(re.findall(r"\d+", text)) >= 3:
        return "Đối chiếu thang đo và thứ tự các con số"
    if re.search(r"[A-Z]{3,}|\d{2,}", raw):
        return "Kiểm tra chữ, nhãn và số do AI tạo"
    return ""


def samples(path, start):
    if Path(path).suffix.lower() not in VIDEO_EXTENSIONS:
        with Image.open(path) as img:
            yield 0, ImageOps.exif_transpose(img).convert("RGB")
        return
    duration = media_seconds(path)
    if not duration or duration <= start:
        raise ValueError(f"Không đọc được thời lượng video nguồn {path}")
    for fraction in (0, .45, .8):
        t = start + (duration - start) * fraction
        cmd = [FFMPEG_PATH, "-v", "error", "-ss", str(t), "-i", str(path),
               "-frames:v", "1", "-c:v", "png", "-f", "image2pipe", "-"]
        data = subprocess.run(cmd, capture_output=True, timeout=30)
        if not data.stdout:
            if fraction:
                continue
            raise ValueError(f"Không đọc được khung hình {path}")
        with Image.open(BytesIO(data.stdout)) as img:
            yield t, img.convert("RGB")


def inspect_media(media, settings, mode):
    frames, issues = [], []
    with TemporaryDirectory(prefix="vc_frames_") as tmp:
        for i, path in enumerate(media, 1):
            spec = settings.get(i, {})
            for n, (time, img) in enumerate(samples(path, spec.get("start", 0))):
                key = f"{i:03d}_{n}"
                name = f"{i:02d} · {time:.1f}s"
                w, h = img.size
                if n == 0 and (min(w, h) < 540 or (mode == "long" and h > w)):
                    issues.append(f"SIZE {i:02d} · Kiểm tra độ nét và khung cắt {w}×{h}.")
                img.thumbnail((1440, 1440))
                if ImageStat.Stat(img.convert("L")).stddev[0] < 4:
                    issues.append(f"BLANK {name} · Hình gần như một màu.")
                if spec.get("type", "media") == "media":
                    img.save(Path(tmp) / f"{key}.png")
                if mode == "short" and h > w:
                    img = ImageOps.fit(img, (360, 640))
                    y = spec.get("caption_y", SHORT_CAPTION_Y) // 3
                    ImageDraw.Draw(img).rectangle((12, y+15, 348, y+75), outline="#ED6814", width=3)
                else:
                    img.thumbnail((600, 400))
                buf = BytesIO()
                img.save(buf, "JPEG", quality=85)
                frames.append((i, name, key, b64encode(buf.getvalue()).decode()))
        recognized = read_ocr(tmp) if any(Path(tmp).glob("*.png")) else {}
        if recognized is None:
            issues.append("OCR · Không chạy được Windows OCR. Cần xem thủ công.")
        for _, name, key, _ in frames:
            text = (recognized or {}).get(key, "")
            issue = inspect_text(text)
            if issue:
                issues.append(f"OCR {name} · {issue} · {text[:100]}")
    return frames, issues


def write_report(path, mode, lines, frames, issues):
    body = ["""<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vắt Chanh · Rà soát V4</title><style>
body{font:16px/1.5 Segoe UI,sans-serif;background:#faf7f2;color:#292524;max-width:1060px;margin:auto;padding:24px}
section{border-top:1px solid #d6d3d1;padding:12px 0} article{display:flex;gap:12px;flex-wrap:wrap}
figure{margin:0;max-width:100%}img{max-width:100%;max-height:460px;border-radius:8px}
li{overflow-wrap:anywhere}small,figcaption{color:#69402b}h2{font-size:18px}
</style><body>""", f"<h1>Vắt Chanh · {mode} · {len(lines)} cảnh</h1>",
            "<p>Khung cam dự kiến vùng phụ đề dọc. Xem lại chữ, thang đo, khuôn mặt Chanh, nguồn và quyền sử dụng trước khi đăng. OCR chỉ lấy mẫu.</p>",
            f"<h2>{len(issues)} mục cần xem</h2><ul>"]
    body.extend(f"<li>{escape(issue)}</li>" for issue in issues)
    body.append("</ul>")
    for index, line in enumerate(lines, 1):
        body.append(f"<section><h2>{index:02d} · {escape(line)}</h2><article>")
        for i, stamp, _, data in frames:
            if i == index:
                body.append(f'<figure><img alt="Cảnh {stamp}" src="data:image/jpeg;base64,{data}"><figcaption>{stamp}</figcaption></figure>')
        body.append("</article></section>")
    Path(path).write_text("\n".join(body) + "</body></html>", encoding="utf-8")


def review(project, mode, lines, media, settings, *, report=None, strict=False,
           visual=False, source_mode=None, outro=False, extra=()):
    issues = list(extra) + script_issues(project, source_mode or mode, lines, settings)
    issues += credit_issues(RESOURCES_DIR, mode, outro)
    frames = []
    if visual or report or strict:
        print(f"[V4] Kiểm tra hình của {len(media)} cảnh…", flush=True)
        frames, warnings = inspect_media(media, settings, mode)
        issues.extend(warnings)
    for issue in issues:
        print(f"  ! {issue}")
    if report:
        write_report(report, mode, lines, frames, issues)
        print(f"[V4] {report}")
    if strict and issues:
        raise ValueError(f"Chế độ kiểm tra chặt còn {len(issues)} mục cần xử lý.")
    return issues
