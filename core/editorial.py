"""V4 story structures, traceable claims and offline asset review."""
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

TEMPLATES = {
    "explain": ("Giải thích", [
        "Hiện tượng bạn gặp là gì?", "Nhìn kỹ bộ phận này.",
        "Cơ chế nào tạo ra hiện tượng?", "Khi nào kết quả sẽ khác?",
        "Bạn có thể tự kiểm tra thế nào?", "Chốt một mẹo dùng được ngay.",
    ]),
    "test": ("Thử nghiệm", [
        "Hai cách dùng này khác nhau bao nhiêu?", "Cho xem thiết bị và điều kiện thử.",
        "Ghi nhận lần đo đầu tiên.", "Chỉ đổi một yếu tố, đo lại.",
        "Đối chiếu kết quả và giới hạn của phép đo.", "Kết luận từ lần thử này.",
    ]),
    "guide": ("Hướng dẫn", [
        "Bạn đang gặp vướng mắc gì?", "Tìm đúng phần cần kiểm tra.",
        "Minh họa thao tác đầu tiên.", "Thử thao tác tiếp theo.",
        "Dấu hiệu nào cho thấy đã thành công?", "Hỏi người xem về thiết bị họ dùng.",
    ]),
    "compare": ("So sánh", [
        "Cùng nhu cầu, chọn phương án nào?", "Chọn tiêu chí so sánh.",
        "Minh họa phương án thứ nhất.", "Đối chiếu với phương án thứ hai.",
        "Chỉ ra đánh đổi trong thực tế.", "Mỗi phương án phù hợp với ai?",
    ]),
    "warning": ("Cảnh báo", [
        "Đâu là dấu hiệu cần lưu ý?", "Nêu phạm vi áp dụng và mẫu thiết bị.",
        "Dùng sơ đồ để giải thích nguyên nhân.", "Phân biệt rủi ro và tình huống bình thường.",
        "Đối chiếu hướng dẫn của nhà sản xuất.", "Tóm tắt cách xử lý có căn cứ.",
    ]),
}
CLAIM = re.compile(r"\d|gấp đôi|gấp ba|một nửa|tăng gấp|tuyệt đối|chắc chắn|luôn luôn|"
                   r"cấm |phải |không bao giờ|dễ cháy|an toàn|quá nhiệt|nổ |gây |bảo hành", re.I)
ALARM = re.compile(r"luộc chín|đốt khét|chết dần|mất oan|nướng phồng|chết pin|cấm ", re.I)
SOURCE_HEADER = """# Hồ sơ kiểm chứng

Chép nguyên văn lời thoại đã duyệt, kèm đường dẫn tài liệu gốc hoặc tệp đo trong dự án.
Ghi rõ mẫu thiết bị, điều kiện đo, phạm vi áp dụng và ngày đối chiếu. Thêm dòng khi cần.
Dùng short:01 cho kịch bản dọc, long:01 cho kịch bản ngang. Thay dấu gạch đứng trong lời bằng /.

| Cảnh | Lời thoại | URL hoặc tệp | Điều kiện và giới hạn | Ngày đối chiếu |
|---|---|---|---|---|
"""


def seed_editorial(project, template="explain"):
    """Opt in an existing project without overwriting any user data."""
    p = Path(project)
    if not p.is_dir() or template not in TEMPLATES:
        raise ValueError("Không tìm thấy thư mục dự án hoặc mẫu kịch bản.")
    (p / "footage").mkdir(exist_ok=True)
    (p / "evidence").mkdir(exist_ok=True)
    config = p / "studio_v4.json"
    if not config.exists():
        config.write_text(json.dumps({
            "version": 4, "template": template, "short": {}, "long": {},
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sources = p / "sources.md"
    if not sources.exists():
        rows = []
        for mode, name in (("short", "script_short_vi.txt"), ("long", "script_vi.txt")):
            if (p / name).exists():
                for idx, line in enumerate(read_lines(p / name), 1):
                    rows.append(f"| {mode}:{idx:02d} | {line.replace('|', '/')} | | | |")
        sources.write_text(SOURCE_HEADER + "\n".join(rows) + "\n", encoding="utf-8")


def read_lines(path):
    lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    result = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        line = re.sub(r"^\d{1,3}\s*[.\-_:](?!\d)\s*", "", line).strip()
        if not line:
            raise ValueError("Có cảnh chưa có lời thoại.")
        result.append(line)
    return result


def project_file(project, relative):
    p = Path(project).resolve()
    f = (p / relative).resolve()
    if not f.is_relative_to(p) or not f.is_file():
        raise ValueError(f"Không tìm thấy tệp trong dự án: {relative}")
    return f


def source_rows(project, mode):
    path = Path(project) / "sources.md"
    if not path.exists():
        return {}
    rows = {}
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        fields = [x.strip() for x in raw.strip().strip("|").split("|")]
        if len(fields) != 5 or not re.fullmatch(mode + r":\d+", fields[0]):
            continue
        scene, line, ref, conditions, when = fields
        try:
            if not line or not ref or not conditions or date.fromisoformat(when) > date.today():
                continue
            link = urlparse(ref)
            if link.scheme not in {"http", "https"} or not link.hostname or " " in ref:
                project_file(project, ref)
        except (ValueError, OSError):
            continue
        rows.setdefault(int(scene.split(":")[1]), []).append((line, ref))
    return rows


def script_issues(project, mode, lines, scenes=None):
    rows = source_rows(project, mode)
    issues = []
    if not (Path(project) / "sources.md").is_file():
        issues.append("SOURCE_FILE · Chưa có sources.md.")
    for i, line in enumerate(lines, 1):
        scene = (scenes or {}).get(i, {})
        if any(line in beats for _, beats in TEMPLATES.values()) or line.startswith("["):
            issues.append(f"DRAFT {i:02d} · Thay lời gợi ý bằng kịch bản.")
        if CLAIM.search(line) or scene.get("type") == "chart":
            if not any(line.replace("|", "/") == claim for claim, _ in rows.get(i, [])):
                issues.append(f"SOURCE {i:02d} · Cần đối chiếu lời, nguồn, điều kiện và ngày.")
        if ALARM.search(line):
            issues.append(f"TONE {i:02d} · Kiểm tra mức độ cảnh báo.")
        if mode == "short" and len(line.split()) > 18:
            issues.append(f"PACE {i:02d} · Câu dài, nghe lại nhịp đọc.")
    if (mode == "short" and lines and lines[-1].endswith(("...", "…"))
            and Path(project).parent.name == "projects"):
        endings = []
        for file in Path(project).parent.glob("*/script_short_vi.txt"):
            if file.parent != Path(project) and not file.parent.name.startswith("_"):
                tail = file.read_text(encoding="utf-8-sig", errors="replace").strip()
                if tail:
                    endings.append(tail.endswith(("...", "…")))
        if len(endings) >= 4 and sum(endings) / len(endings) > .5:
            issues.append(f"ENDING · {sum(endings)}/{len(endings)} kịch bản khác cũng kết bỏ lửng. Thử chốt bằng mẹo hoặc câu hỏi.")
    return issues


def credit_issues(resources, mode, outro=False):
    resources = Path(resources)
    credits = resources / "CREDITS.md"
    content = credits.read_text(encoding="utf-8") if credits.exists() else ""
    manifest = resources / "assets.sha256"
    hashes = {}
    if manifest.is_file():
        for line in manifest.read_text(encoding="utf-8-sig").splitlines():
            checksum, _, filename = line.partition("  ")
            hashes[filename] = checksum.lower()
    bgm = ["bgm_vi.mp3", "bgm.mp3"]
    extra = ["intro_vi.mp4"] if outro else []
    if mode == "short":
        bgm.insert(0, "bgm_shorts.mp3")
        extra = ["sfx_pop.wav", "sfx_whoosh.wav", "logo_vi.jpg"]
        if outro:
            extra.append("shorts_cta_vi.mp3")
    tracks = [next((n for n in bgm if (resources/n).exists()), "")] + extra
    issues = []
    for name in tracks:
        path = resources / name
        if not path.is_file():
            continue
        if manifest.is_file() and hashes.get(name) != fingerprint(path):
            issues.append(f"ASSET · {name} khác hồ sơ assets.sha256. Kiểm tra lại nguồn và quyền sử dụng.")
        row = next((s for s in content.splitlines() if s.startswith("|") and f"`{name}`" in s), "")
        cols = [s.strip() for s in row.strip("|").split("|")]
        try:
            dated = date.fromisoformat(cols[4]) <= date.today()
        except (IndexError, ValueError):
            dated = False
        if not dated or any(not col or "cần điền" in col.casefold() for col in cols[2:5]):
            issues.append(f"CREDIT · {name} cần nguồn, quyền sử dụng và ngày trong resources/CREDITS.md.")
    return issues


def fingerprint(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sanitize_prompt(text):
    """Avoid painting style codes into generated artwork."""
    colors = {"faf7f2": "warm cream", "1c1917": "charcoal", "f4c430": "lemon yellow",
              "d35400": "terracotta orange", "7cb342": "lime green"}
    return re.sub(r"#([A-Fa-f0-9]{6})\b", lambda m: colors.get(m[1].lower(), "muted color"), text)
