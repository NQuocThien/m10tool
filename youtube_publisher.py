"""Standalone YouTube Publisher window, also launched from Studio V4."""
from pathlib import Path
import sys
import queue
import threading
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
from core import youtube_publisher as api

PRIVACY = {"Riêng tư":"private", "Hẹn giờ":"schedule", "Công khai":"public", "Không công khai":"unlisted"}
STATES = {"waiting":"Đợi công khai", "paused":"Tạm dừng", "posted":"Đã bình luận · mở để ghim",
          "uploading":"Kiểm tra tải lên", "sending":"Đối chiếu bình luận", "blocked":"Bị chặn",
          "uploaded":"Đã tải lên"}
BASE = Path(__file__).resolve().parent


def describe(exc):
    if isinstance(exc, ValueError):
        return str(exc)
    if hasattr(exc, "resp"):
        return f"YouTube HTTP {exc.resp.status} · {getattr(exc, 'reason', '')[:140]}"
    return f"{type(exc).__name__} · Kiểm tra mạng, quyền Google và trạng thái tác vụ trước khi thử lại."


class Publisher:
    def __init__(self, root, project):
        self.root = root
        self.project = project
        self.jobs = api.Jobs()
        self.channel = self.yt = self.file = None
        self.busy = False
        self.results = queue.Queue()
        root.title("Vắt Chanh V4 · YouTube Publisher")
        root.geometry("850x740")
        root.protocol("WM_DELETE_WINDOW", self.close)
        box = ttk.Frame(root, padding=14)
        box.pack(fill="both", expand=True)
        self.box = box
        self.note = tk.StringVar(value="Chọn MP4 để xem trước hoặc nhập URL video đã đăng.")
        self.account = tk.StringVar(value="Chưa kết nối")
        top = self.row()
        self.button(top,"Kết nối Google", self.login)
        self.button(top,"Dùng phiên đã lưu", lambda:self.run(api.connect,self.connected))
        self.button(top,"Quên phiên",self.forget)
        ttk.Label(top,textvariable=self.account).pack(side="left",padx=6)
        tabs = ttk.Notebook(box)
        tabs.pack(fill="x",pady=6)
        up, existing = ttk.Frame(tabs,padding=8),ttk.Frame(tabs,padding=8)
        tabs.add(up,text="  Tải video mới  ")
        tabs.add(existing,text="  Video đã có trên YouTube  ")
        r=self.row(up)
        self.button(r,"Chọn MP4",self.choose)
        self.filename=tk.StringVar(value="Chưa chọn tệp")
        ttk.Label(r,textvariable=self.filename).pack(side="left",padx=6)
        self.title=self.entry(self.row(up),"Tiêu đề")
        ttk.Label(up,text="Mô tả").pack(anchor="w")
        self.description=ScrolledText(up,height=3,wrap="word")
        self.description.pack(fill="x")
        r=self.row(up)
        self.privacy=self.combo(r,list(PRIVACY),18)
        self.schedule=self.entry(r,"Giờ VN · YYYY-MM-DD HH:MM")
        r=self.row(up)
        self.kids=self.combo(r,["Dành cho trẻ em?","Không dành cho trẻ em","Dành cho trẻ em"],24)
        self.ai=self.combo(r,["Khai báo nội dung tổng hợp?","Không","Có"],30)
        self.button(r,"Xem lại và tải lên",self.upload)
        self.url=self.entry(self.row(existing),"URL hoặc ID")
        r=self.row(existing)
        self.button(r,"Theo dõi và bình luận khi công khai",self.follow)
        self.button(r,"Xem bình luận gần đây",self.read_comments)
        ttk.Label(existing,text="Chỉ áp dụng cho video thuộc kênh đã kết nối.").pack(anchor="w")
        ttk.Label(box,text="Bình luận của kênh khi video công khai · Để trống nếu chỉ muốn tải video").pack(anchor="w")
        self.msg=ScrolledText(box,height=2,wrap="word")
        self.msg.pack(fill="x")
        r=self.row()
        self.button(r,"Kiểm tra ngay",self.poll)
        self.button(r,"Dừng / tiếp tục bình luận",self.toggle)
        self.button(r,"Mở để ghim",self.open_comment)
        self.button(r,"Xem để thả tim",self.read_selected)
        self.table=ttk.Treeview(box,columns=("id","state","msg"),show="headings",height=4)
        for key,label,w in [("id","Video",150),("state","Tác vụ",195),("msg","Bình luận dự kiến",405)]:
            self.table.heading(key,text=label)
            self.table.column(key,width=w)
        self.table.pack(fill="both",expand=True)
        ttk.Label(box,text="Kiểm tra mỗi 90 giây khi đã kết nối. Ghim và thả tim trực tiếp trên YouTube.").pack(anchor="w",pady=5)
        ttk.Label(box,textvariable=self.note,wraplength=780,foreground="#006c69").pack(anchor="w")
        self.rows={}
        self.watches={}
        self.inbox=[]
        r=self.row()
        self.button(r,"Bật / tắt tìm bình luận mới",self.watch)
        self.inbox_btn=ttk.Button(r,text="Bình luận mới (0)",command=self.open_inbox)
        self.inbox_btn.pack(side="left",padx=4)
        self.watch_text=tk.StringVar(value="Theo dõi trong phiên này")
        ttk.Label(r,textvariable=self.watch_text).pack(side="left",padx=5)
        root.after(150,self.finish)
        root.after(90000,self.timer)

    def row(self,parent=None):
        r=ttk.Frame(parent or self.box)
        r.pack(fill="x",pady=4)
        return r

    @staticmethod
    def entry(row,label):
        ttk.Label(row,text=label).pack(side="left",padx=5)
        e=ttk.Entry(row)
        e.pack(side="left",fill="x",expand=True)
        return e

    @staticmethod
    def button(row,label,callback):
        ttk.Button(row,text=label,command=callback).pack(side="left",padx=3)

    @staticmethod
    def combo(row,values,width):
        e=ttk.Combobox(row,values=values,width=width,state="readonly")
        e.current(0)
        e.pack(side="left",padx=3)
        return e

    def choose(self):
        name=filedialog.askopenfilename(initialdir=self.project,filetypes=[("Video MP4","*.mp4")])
        if not name:
            return
        try:
            title,desc,msg=api.draft(name)
        except (ValueError,OSError,KeyError,IndexError,TypeError) as exc:
            return messagebox.showerror("Không đọc được bộ đăng",describe(exc))
        self.file=Path(name)
        self.filename.set(self.file.name)
        self.title.delete(0,"end")
        self.title.insert(0,title)
        for widget,text in [(self.description,desc),(self.msg,msg)]:
            widget.delete("1.0","end")
            widget.insert("1.0",text)
        for combo in [self.privacy,self.kids,self.ai]:
            combo.current(0)
        self.schedule.delete(0,"end")
        self.note.set("Bản nháp cục bộ. Kiểm tra đúng MP4, quyền tài nguyên, câu hỏi và thông tin đăng.")

    def run(self, task, then):
        if self.busy:
            return
        self.busy=True
        self.note.set("Đang xử lý…")
        def work():
            try:
                self.results.put((then,task(),None))
            except Exception as exc:
                self.results.put((None,None,describe(exc)))
        threading.Thread(target=work,daemon=True).start()

    def finish(self):
        try:
            then,data,error=self.results.get_nowait()
            self.busy=False
            if error:
                self.note.set(error)
                self.refresh()
            else:
                then(data)
        except queue.Empty:
            pass
        finally:
            self.root.after(150,self.finish)

    def login(self):
        if self.busy:
            return
        name=filedialog.askopenfilename(title="Chọn OAuth Desktop app của Google Cloud",
                                        filetypes=[("OAuth JSON","*.json")])
        if name:
            self.run(lambda:api.connect(name),self.connected)

    def connected(self,session):
        self.clear_watches()
        self.yt,self.channel,title=session
        self.account.set(f"{title} · {self.channel}")
        self.refresh()
        self.poll()

    def forget(self):
        if self.busy or not messagebox.askyesno("Quên phiên","Xóa phiên Google đã lưu trên máy? Lịch đã đặt trên YouTube vẫn giữ nguyên."):
            return
        import keyring
        try:
            keyring.delete_password(api.VAULT,"oauth")
        except keyring.errors.PasswordDeleteError:
            pass
        self.yt=self.channel=None
        self.clear_watches()
        self.account.set("Chưa kết nối")
        self.refresh()
        self.note.set("Đã ngắt phiên trên máy. Có thể thu hồi quyền tại tài khoản Google.")

    def ready(self):
        if self.busy or not self.channel:
            messagebox.showinfo("YouTube","Đợi thao tác hiện tại hoàn tất hoặc kết nối đúng kênh trước.")
            return False
        return True

    def upload(self):
        if not self.ready() or not self.file:
            return
        path=self.file
        msg=self.msg.get("1.0","end-1c").strip()
        try:
            body=api.metadata(self.title.get(),self.description.get("1.0","end-1c"),
                              PRIVACY[self.privacy.get()],self.schedule.get(),
                              *[None if c.current()==0 else c.current()==2 for c in (self.kids,self.ai)])
        except ValueError as e:
            return messagebox.showerror("Bản nháp",str(e))
        if msg and body["status"]["selfDeclaredMadeForKids"]:
            return messagebox.showwarning("Bình luận","Xóa nội dung bình luận khi video dành cho trẻ em.")
        summary=(f"{self.account.get()}\n{path}\n{body['snippet']['title']}\n"
                 f"{self.privacy.get()} {self.schedule.get()} · {self.kids.get()} · Nội dung tổng hợp: {self.ai.get()}\n"
                 f"Bình luận khi công khai: {msg or 'Không đăng'}")
        if messagebox.askyesno("Xác nhận tải lên YouTube",summary,default="no"):
            self.run(lambda:self.jobs.upload(self.yt,self.channel,path,body,msg),self.submitted)

    def follow(self):
        if not self.ready():
            return
        try:
            vid=api.video_id(self.url.get())
        except ValueError as exc:
            return messagebox.showerror("Video",str(exc))
        msg=self.msg.get("1.0","end-1c").strip()
        if not msg:
            return messagebox.showinfo("Thiếu lời","Nhập bình luận của kênh ở ô bên dưới.")
        if messagebox.askyesno("Cho phép đăng khi công khai",
               f"{self.account.get()}\nVideo {vid}\n{msg}\nNếu video đã công khai, agent sẽ đăng ngay.",default="no"):
            self.run(lambda:self.jobs.track(self.yt,self.channel,vid,msg),self.submitted)

    def submitted(self,_):
        self.refresh()
        self.poll()

    def refresh(self):
        old=self.table.selection()
        self.table.delete(*self.table.get_children())
        self.rows={}
        for row in self.jobs.rows(self.channel):
            key=row["job"]
            self.rows[key]=row
            label=STATES[row["state"]]
            if row["vid"] in self.watches:
                label="● "+label
            self.table.insert("","end",iid=key,values=(row["vid"] or key[:12],label,row["message"][:120]))
        if old and old[0] in self.rows:
            self.table.selection_set(old[0])

    def selected(self):
        ids=self.table.selection()
        if ids:
            return self.rows[ids[0]]
        self.note.set("Chọn một video trong danh sách.")

    def toggle(self):
        if self.ready() and (r:=self.selected()) and r["state"] in ("waiting","paused"):
            self.jobs.pause(self.channel,r["vid"],r["state"]=="waiting")
            self.refresh()
            self.note.set("Đã cập nhật theo dõi. Lịch đăng trên YouTube vẫn giữ nguyên.")

    def clear_watches(self):
        self.watches.clear()
        self.inbox.clear()
        self.watch_text.set("Theo dõi trong phiên này")
        self.inbox_btn.config(text="Bình luận mới (0)")

    def watch(self):
        if not self.ready():
            return
        row=self.selected()
        if not row or not row["vid"]:
            return
        vid=row["vid"]
        if vid in self.watches:
            del self.watches[vid]
        else:
            self.watches[vid]=set()
        self.watch_text.set(f"Đang tìm trên {len(self.watches)} video · trong phiên")
        self.refresh()
        self.poll()

    def open_inbox(self):
        win=tk.Toplevel(self.root)
        win.title("Bình luận gần đây · Nhấp đúp để mở và thả tim")
        view=tk.Listbox(win,width=94,height=14)
        view.pack(fill="both",expand=True)
        entries=list(self.inbox)
        for vid,cid,name,text in entries:
            view.insert("end",f"{vid} · {name} · {text[:160]}")
        def visit(event):
            if view.curselection():
                vid,cid,*_=entries[view.curselection()[0]]
                webbrowser.open(api.comment_link(vid,cid))
        view.bind("<Double-1>",visit)

    def poll(self):
        if not self.ready():
            return
        def work():
            links,errors=[],[]
            for r in self.jobs.rows(self.channel):
                if r["state"] not in ("waiting","sending"):
                    continue
                try:
                    link=self.jobs.check(self.yt,self.channel,r)
                    if link:
                        links.append(link)
                except Exception as exc:
                    errors.append(r["vid"]+" · "+describe(exc))
            fresh=[]
            for vid,seen in self.watches.items():
                try:
                    if api.owned(self.yt,self.channel,vid)["status"]["privacyStatus"]=="public":
                        fresh.extend((vid,cid,name,text) for cid,author,text,name in api.comments(self.yt,vid)
                                     if cid not in seen and author!=self.channel)
                except Exception as exc:
                    errors.append(vid+" · "+describe(exc))
            return links,errors,fresh
        def done(result):
            self.refresh()
            links,errors,fresh=result
            for vid,cid,name,text in fresh:
                self.watches[vid].add(cid)
            if fresh:
                self.inbox=(fresh+self.inbox)[:200]
                self.inbox_btn.config(text=f"Bình luận mới ({len(self.inbox)})")
                self.root.bell()
            self.note.set(" | ".join(errors)[:350] or "Đã kiểm tra. Chọn dòng đã bình luận để mở lại và ghim.")
            for link in links:
                webbrowser.open(link)
        self.run(work,done)

    def timer(self):
        if self.channel and not self.busy:
            self.poll()
        self.root.after(90000,self.timer)

    def open_comment(self):
        if (r:=self.selected()) and r["cid"]:
            webbrowser.open(api.comment_link(r["vid"],r["cid"]))

    def read_selected(self):
        if r:=self.selected():
            self.read_comments(r["vid"] or "")

    def read_comments(self,video=None):
        if not self.ready():
            return
        try:
            vid=api.video_id(video if video is not None else self.url.get())
        except ValueError as exc:
            return messagebox.showerror("Video",str(exc))
        def work():
            api.owned(self.yt,self.channel,vid)
            return list(api.comments(self.yt,vid))
        def done(rows):
            self.note.set(f"Đã đọc {len(rows)} bình luận cấp đầu gần đây.")
            win=tk.Toplevel(self.root)
            win.title("Chọn bình luận · Nhấp đúp để mở trên YouTube")
            term=tk.StringVar(win)
            ttk.Entry(win,textvariable=term).pack(fill="x")
            view=tk.Listbox(win,width=90,height=16)
            view.pack(fill="both",expand=True)
            links=[]
            def search(*_):
                links.clear()
                view.delete(0,"end")
                for cid,author,text,name in rows:
                    if author!=self.channel and term.get().casefold() in (text+name).casefold():
                        view.insert("end",f"{name} · {text[:180]}")
                        links.append(api.comment_link(vid,cid))
            term.trace_add("write",search)
            view.bind("<Double-1>",lambda e: webbrowser.open(links[view.curselection()[0]]) if view.curselection() else None)
            search()
        self.run(work,done)

    def close(self):
        if self.busy:
            return messagebox.showinfo("YouTube","Vui lòng chờ tác vụ hoàn tất trước khi đóng.")
        if self.channel and any(r["state"] in ("waiting","sending") for r in self.jobs.rows(self.channel)):
            if not messagebox.askyesno("Tạm ngừng theo dõi","Đóng cửa sổ sẽ ngừng kiểm tra. Bạn có thể mở lại và dùng phiên đã lưu. Lịch đăng trên YouTube vẫn hoạt động. Đóng?"):
                return
        self.root.destroy()


if __name__ == "__main__":
    root=tk.Tk()
    Publisher(root,sys.argv[1] if len(sys.argv)>1 else BASE/"projects")
    root.mainloop()
