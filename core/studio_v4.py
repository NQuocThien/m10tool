"""V4 Studio controls. All Tk updates happen on the main thread."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

from .config import BASE_DIR, PROJECTS_DIR, RESOURCES_DIR
from .editorial import read_lines, seed_editorial
from .media_plan import draw_chart, scene_settings

SHORTS = ".agents/skills/shorts-maker/scripts/build_shorts.py"
AUDIT = ".agents/skills/youtube-strategist/scripts/audit_channel.py"


class StudioV4:
    def __init__(self, app, notebook):
        self.app = app
        self.busy = False
        self.strict = tk.BooleanVar(value=False)
        self.heading = tk.StringVar(value="Chọn dự án ở thẻ Dựng Video")
        tab = ttk.Frame(notebook, style="Dark.TFrame")
        notebook.add(tab, text="  Biên tập V4  ")
        box = ttk.Frame(tab, style="Card.TFrame", padding=14)
        box.pack(fill="both", expand=True, padx=4, pady=6)
        ttk.Label(box, textvariable=self.heading, style="Card.TLabel").pack(anchor="w")
        row = self.row(box)
        self.mode = ttk.Combobox(row, values=("Short 9:16", "Video 16:9"), state="readonly",
                                 width=16, textvariable=app.source_format)
        self.mode.bind("<<ComboboxSelected>>", app.on_project_selected)
        self.mode.pack(side="left", padx=2)
        self.mode.current(0)
        self.button(row, "Thêm tệp V4", self.init)
        self.button(row, "Nguồn", lambda: self.open_file("sources.md"))
        self.button(row, "Cấu hình", lambda: self.open_file("studio_v4.json"))
        self.button(row, "Quyền tài nguyên", lambda: os.startfile(Path(RESOURCES_DIR)/"CREDITS.md"))
        row = self.row(box)
        self.button(row, "Gắn cảnh quay", lambda: self.assign("real"))
        self.button(row, "Tạo biểu đồ", lambda: self.assign("chart"))
        self.button(row, "Dùng lại cảnh gốc", lambda: self.assign("media"))
        self.button(row, "Kiểm nguồn", lambda: self.review(script=True))
        self.button(row, "Rà hình và lời", self.review, True)
        tk.Checkbutton(box, text="Dừng trước khi dựng nếu còn cảnh báo (kể cả nguồn và quyền tài nguyên)",
                       variable=self.strict, bg="#1E293B", fg="#F8FAFC", selectcolor="#0F172A",
                       activebackground="#1E293B", activeforeground="#FFFFFF").pack(anchor="w", pady=3)
        ttk.Separator(box).pack(fill="x", pady=8)
        row = self.row(box)
        self.button(row, "Kiểm tra kho", lambda: self.run([AUDIT]))
        self.button(row, "Nhập CSV Studio", self.analytics, True)
        self.button(row, "Đăng YouTube", self.publisher)
        ttk.Label(row, text="Lưu lịch sử theo ID và mốc chốt trên máy", style="CardMuted.TLabel").pack(side="left", padx=8)
        self.output = ScrolledText(box, height=7, wrap="word", font=("Segoe UI", 10),
                                   bg="#0F172A", fg="#E2E8F0", relief="flat", padx=10, pady=8)
        self.output.pack(fill="both", expand=True, pady=4)
        self.output.insert("end", "Chọn dự án ở thẻ Dựng Video. Rà hình và lời tạo báo cáo cục bộ, không gọi TTS.\n"
                           "Với dự án cũ, Thêm tệp V4 chỉ tạo những tệp còn thiếu.")

    @staticmethod
    def row(parent):
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        return row

    @staticmethod
    def button(parent, text, command, primary=False):
        ttk.Button(parent, text=text, command=command,
                   style="Primary.TButton" if primary else "Secondary.TButton").pack(side="left", padx=3)

    def select(self, slug):
        self.heading.set(f"Dự án đang chọn · {slug}")
        self.mode.current(0 if (Path(PROJECTS_DIR)/slug/"script_short_vi.txt").exists() else 1)

    @property
    def project(self):
        slug = self.app.cbo_project.get()
        if not slug or not (Path(PROJECTS_DIR)/slug).is_dir():
            raise ValueError("Hãy chọn dự án ở thẻ Dựng Video.")
        return Path(PROJECTS_DIR)/slug

    def init(self, file=None):
        try:
            p = self.project
            seed_editorial(p)
            self.app.log(f"[V4] {p.name} · Đã kiểm tra các tệp biên tập.")
            if file:
                os.startfile(p/file)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Biên tập", str(exc))

    def open_file(self, filename):
        self.init(filename)

    def assign(self, kind):
        from tempfile import TemporaryDirectory
        try:
            p = self.project
            key = "long" if self.mode.current() else "short"
            script = p/("script_vi.txt" if key == "long" else "script_short_vi.txt")
            if not script.exists():
                raise ValueError(f"Cần {script.name}. Nếu cắt từ video dài, chọn Video 16:9 để chỉnh cảnh gốc.")
            lines = read_lines(script)
            number = simpledialog.askinteger("Chọn cảnh", f"Số cảnh trong {script.name} (1–{len(lines)})",
                                             minvalue=1, maxvalue=len(lines))
            if not number:
                return
            seed_editorial(p)
            config = p/"studio_v4.json"
            data = json.loads(config.read_text(encoding="utf-8-sig"))
            previous = scene_settings(p, key, len(lines)).get(number)
            if previous and not messagebox.askyesno("Đổi cảnh", "Thay cấu hình của cảnh này? Tệp gốc được giữ lại."):
                return
            group = data.setdefault(key, {})
            for i in list(group):
                if int(i) == number:
                    del group[i]
            if kind == "real":
                selected = filedialog.askopenfilename(title="Chọn cảnh quay hoặc ảnh thật",
                    filetypes=[("Media", "*.mp4 *.mov *.m4v *.webm *.mkv *.avi *.jpg *.jpeg *.png *.webp")])
                if not selected:
                    return
                file = Path(selected)
                dest = p/"footage"/file.name
                if file.resolve() != dest.resolve():
                    if dest.exists():
                        raise ValueError("Tên tệp đã có trong footage/. Chọn tệp ở đó hoặc đổi tên bản mới.")
                    shutil.copy2(file, dest)
                group[str(number)] = {"type": "real", "file": dest.relative_to(p).as_posix()}
            elif kind == "chart":
                fields = {}
                for k, question in (("title", "Tiêu đề"), ("unit", "Đơn vị dùng chung"),
                                    ("source", "Nguồn rút gọn trên hình"), ("values", "Nhập 2–4 cặp, ví dụ A=30; B=50")):
                    value = simpledialog.askstring("Biểu đồ", question)
                    if not value:
                        return
                    fields[k] = value.strip()
                pairs = [item.rsplit("=", 1) for item in fields["values"].split(";")]
                fields["values"] = {a.strip(): float(b.strip().replace(",", ".")) for a, b in pairs}
                if len(pairs) != len(fields["values"]) or "" in fields["values"]:
                    raise ValueError("Mỗi cột cần nhãn riêng.")
                with TemporaryDirectory() as tmp:
                    draw_chart(fields, Path(tmp)/"preview.png", key == "short")
                group[str(number)] = {"type": "chart", **fields}
            temp = config.with_suffix(".json.tmp")
            temp.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
            temp.replace(config)
            self.app.log(f"[V4] {p.name} · {key} · Cảnh {number} · {kind}")
        except (ValueError, OSError, TypeError, KeyError) as exc:
            messagebox.showerror("Không lưu được cảnh", str(exc))

    def review(self, script=False):
        try:
            p = self.project
        except ValueError as exc:
            messagebox.showwarning("Rà soát", str(exc))
            return
        mode = "long" if self.mode.current() else "short"
        if script:
            self.run(["make_video.py", p.name, "--check-script", mode])
            return
        self.run(["make_video.py" if mode == "long" else SHORTS, p.name, "--review"],
                 p/f"review_{mode}.html")

    def publisher(self):
        args = [sys.executable, str(Path(BASE_DIR)/"youtube_publisher.py")]
        if self.app.cbo_project.get():
            args.append(str(self.project))
        subprocess.Popen(args, cwd=BASE_DIR)

    def analytics(self):
        csv = filedialog.askopenfilename(title="Xuất từ YouTube Studio", filetypes=[("CSV", "*.csv")])
        if not csv:
            return
        instant = simpledialog.askstring("Mốc chốt dữ liệu",
            "Nhập thời điểm chốt dữ liệu, ví dụ 2026-12-10 19:30 (giờ Việt Nam).\n"
            "Để trống nếu CSV đã có cột As of hoặc chưa biết mốc chốt.")
        if instant is not None:
            args = [AUDIT, "--csv", csv, "--history", str(Path(PROJECTS_DIR)/"analytics_v4.sqlite")]
            self.run(args + (["--as-of", instant.strip()] if instant.strip() else []))

    def run(self, args, report=None):
        if self.busy:
            messagebox.showinfo("V4", "Đang chạy kiểm tra. Hãy chờ báo cáo hiện tại.")
            return
        self.busy = True
        self.output.delete("1.0", "end")
        self.output.insert("end", "Đang kiểm tra…")
        def finish(text, ok):
            self.busy = False
            self.output.delete("1.0", "end")
            self.output.insert("end", text)
            if ok and report and report.is_file():
                os.startfile(report)
            elif not ok:
                self.app.log("[V4] Kiểm tra chưa hoàn thành. Xem chi tiết ở thẻ Biên tập V4.")
        def work():
            try:
                result = subprocess.run([sys.executable, "-u", *args], cwd=BASE_DIR,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
                self.app.root.after(0, finish, result.stdout, result.returncode == 0)
            except OSError as exc:
                self.app.root.after(0, finish, str(exc), False)
        threading.Thread(target=work, daemon=True).start()
