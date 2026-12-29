"""Small modal source editor. Execution remains in Workbench."""
import re
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog

from . import projects
from .gui import palette

TOKENS = re.compile(
    r'(?P<comment>//[^\n]*|/\*.*?(?:\*/|\Z))|(?P<string>"(?:\\.|[^"\\\n])*")'
    r'|(?P<keyword>\b(?:module|endmodule|input|output|wire|reg|logic|integer|assign|'
    r'initial|begin|end|always|posedge|negedge|if|else|case|endcase|for|task|endtask|'
    r'parameter|localparam|repeat)\b)|(?P<system>\$\w+)', re.S)


def create(app, importing=False):
    def t(en, zh):
        return zh if app.zh else en

    root = app.root
    original = None
    kind = "comb"
    if importing:
        path = filedialog.askopenfilename(parent=root, filetypes=[("lab.json", "lab.json")])
        if not path:
            return
        original = Path(path)
    else:
        choice = simpledialog.askinteger(
            t("New lab", "新建实验"),
            t("1   Combinational · comparator\n2   Sequential · toggle\n3   Blank · starts with FAIL",
              "1   组合逻辑 · 四位比较器\n2   时序逻辑 · 翻转器\n3   空白 · 初始自检失败"),
            initialvalue=1, minvalue=1, maxvalue=3, parent=root)
        if choice is None:
            return
        kind = ("comb", "seq", "blank")[choice-1]
    name = simpledialog.askstring(t("Project", "实验工程"),
                                  t("New folder name", "新工程目录名"), parent=root)
    if not name:
        return
    folder = filedialog.askdirectory(parent=root, mustexist=True,
                                     title=t("Choose parent folder", "选择存放工程的父目录"))
    if not folder:
        return
    try:
        manifest = projects.create(Path(folder), name, kind, original)
    except (OSError, ValueError) as exc:
        messagebox.showerror("HDL LabKit", str(exc), parent=root)
        return
    app.folder = Path(folder)
    app.labs = [manifest]
    app.select(manifest)
    open_editor(app)


def open_editor(app):
    try:
        doc = projects.load(app.selected)
    except (OSError, ValueError) as exc:
        messagebox.showerror("HDL LabKit", str(exc), parent=app.root)
        return
    app.trust.set(False)
    app.editor = Editor(app, doc)


class Editor(tk.Toplevel):
    def __init__(self, app, doc):
        super().__init__(app.root)
        self.app, self.doc = app, doc
        self.folder = app.selected.parent
        self.zh, self.dark = app.zh, app.dark
        self.pending = None
        self.name = ""
        self.original = ""
        self.geometry("1040x650")
        self.minsize(800, 480)
        self.title("HDL LabKit  /  Verilog")
        self.protocol("WM_DELETE_WINDOW", self.finish)
        self.bind("<Control-s>", lambda _: self.save())
        self.transient(app.root)
        self.bar = tk.Frame(self)
        self.bar.pack(fill="x")
        self.status = tk.Label(self, anchor="w", padx=16, pady=9)
        self.status.pack(side="bottom", fill="x")
        self.files = tk.Listbox(self, width=22, exportselection=False, relief="flat",
                                highlightthickness=0, activestyle="none")
        self.files.pack(side="left", fill="y", padx=(12, 1), pady=(12, 0))
        self.files.bind("<<ListboxSelect>>", self.switch)
        self.gutter = tk.Canvas(self, width=58, highlightthickness=0)
        self.gutter.pack(side="left", fill="y", pady=(12, 0))
        self.scroll = tk.Scrollbar(self)
        self.scroll.pack(side="right", fill="y", pady=(12, 0))
        horizontal = tk.Scrollbar(self, orient="horizontal")
        horizontal.pack(side="bottom", fill="x")
        self.text = tk.Text(self, undo=True, maxundo=100, wrap="none", relief="flat",
                            padx=12, pady=10, font=("Consolas", 12), tabs=("2c",),
                            highlightthickness=0, yscrollcommand=self.scrolled,
                            xscrollcommand=horizontal.set)
        self.text.pack(fill="both", expand=True, pady=(12, 0))
        self.scroll.configure(command=self.text.yview)
        horizontal.configure(command=self.text.xview)
        self.text.bind("<<Modified>>", self.changed)
        self.text.bind("<Configure>", self.numbers)
        self.style()
        hit = projects.diagnostic(self.folder, doc["sources"], app.report)
        self.show(*(hit or (doc["sources"][0], 1)))
        self.grab_set()
        if hit:
            self.after_idle(self.reveal)

    def reveal(self):
        self.text.see("insert")

    def t(self, en, zh):
        return zh if self.zh else en

    def style(self, toggle=None):
        if toggle:
            setattr(self, toggle, not getattr(self, toggle))
        c = self.c = palette(self.dark)
        self.configure(bg=c["bg"])
        self.bar.configure(bg=c["panel"])
        for child in self.bar.winfo_children():
            child.destroy()
        tk.Label(self.bar, text="Verilog", font=("Helvetica", 14, "bold"),
                 bg=c["panel"], fg=c["accent"]).pack(side="left", padx=16)
        for label, action in [
            (self.t("New file", "新建文件"), self.new),
            (self.t("Open file", "打开文件"), self.browse),
            (self.t("Save", "保存"), self.save),
            (self.t("中文", "English"), lambda: self.style("zh")),
            (self.t("Light", "浅色") if self.dark else self.t("Dark", "深色"),
             lambda: self.style("dark")),
            (self.t("Back to simulator", "返回仿真"), self.finish),
        ]:
            primary = action == self.finish
            tk.Button(self.bar, text=label, command=action, relief="flat", bd=0,
                      bg=c["button" if primary else "bg"], fg=c["on" if primary else "ink"],
                      padx=10, pady=8).pack(side="right" if primary else "left", padx=5, pady=12)
        self.files.configure(bg=c["panel"], fg=c["ink"], selectbackground=c["tint"],
                             selectforeground=c["accent"])
        self.status.configure(bg=c["bg"], fg=c["soft"])
        self.gutter.configure(bg=c["panel"])
        self.text.configure(bg=c["panel"], fg=c["ink"], insertbackground=c["ink"],
                            selectbackground=c["button"], selectforeground=c["on"])
        for tag, color in [("comment", "soft"), ("keyword", "accent"),
                           ("string", "warn"), ("system", "bad")]:
            self.text.tag_configure(tag, foreground=c[color])
        self.text.tag_configure("line", background=c["tint"])
        self.text.tag_raise("sel")
        self.numbers()
        self.info()

    def info(self):
        flag = " • " + self.t("Unsaved", "未保存") if self.dirty() else ""
        self.status.configure(text=f"{self.doc.get('name', self.folder.name)}   /   "
                              f"{self.name}{flag}       top  {self.doc['top']}     "
                              f"{self.doc.get('timeout', 15)} s     ·     " +
                              self.t("Configure sources in lab.json", "在 lab.json 配置源文件"))

    def scrolled(self, first, last):
        self.scroll.set(first, last)
        self.numbers()

    def numbers(self, event=None):
        self.gutter.delete("all")
        line = int(self.text.index("@0,0").split(".")[0])
        while True:
            pos = self.text.dlineinfo(f"{line}.0")
            if not pos:
                break
            self.gutter.create_text(48, pos[1], anchor="ne", text=str(line),
                                    font=self.text["font"], fill=self.c["soft"])
            line += 1
            if self.text.compare(f"{line}.0", ">=", "end"):
                break

    def changed(self, event=None):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            self.text.tag_remove("line", "1.0", "end")
            if self.pending:
                self.after_cancel(self.pending)
            self.pending = self.after(120, self.highlight)

    def content(self):
        return self.text.get("1.0", "end-1c")

    def dirty(self):
        return self.content() != self.original.replace("\r\n", "\n")

    def highlight(self):
        self.pending = None
        self.info()
        for tag in TOKENS.groupindex:
            self.text.tag_remove(tag, "1.0", "end")
        data = self.content()
        if self.name != projects.MANIFEST and len(data) <= 64000:
            for i, match in enumerate(TOKENS.finditer(data)):
                if i >= 2500:
                    break
                self.text.tag_add(match.lastgroup, f"1.0+{match.start()}c", f"1.0+{match.end()}c")
        self.numbers()

    def refresh(self):
        names = [projects.MANIFEST, *self.doc["sources"]]
        if self.name not in names:
            names.append(self.name)
        self.files.delete(0, "end")
        self.files.insert("end", *names)
        self.files.selection_set(names.index(self.name))
        self.files.see(names.index(self.name))

    def show(self, name, line=1):
        try:
            data = projects.read(self.folder, name)
        except (OSError, ValueError) as exc:
            self.error(exc)
            return
        self.name, self.original = name, data
        self.refresh()
        self.text.delete("1.0", "end")
        self.text.insert("1.0", data.replace("\r\n", "\n"))
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.text.tag_remove("line", "1.0", "end")
        if 1 <= line <= data.count("\n")+1:
            self.text.mark_set("insert", f"{line}.0")
            self.text.tag_add("line", f"{line}.0", f"{line}.end+1c")
            self.text.see("insert")
        self.text.focus_set()
        if self.pending:
            self.after_cancel(self.pending)
        self.highlight()

    def error(self, exc):
        messagebox.showerror("HDL LabKit", str(exc), parent=self)

    def save(self):
        if not self.dirty():
            return True
        text = self.content()
        if "\r\n" in self.original:
            text = text.replace("\n", "\r\n")
        try:
            projects.save(self.folder, self.name, text, self.original)
            self.original = text
            if self.name == projects.MANIFEST:
                self.doc = projects.validate(self.folder, text)
                self.refresh()
            self.info()
            self.app.reset_results()
            return True
        except (OSError, ValueError) as exc:
            self.error(exc)
            return False

    def proceed(self):
        if not self.dirty():
            return True
        answer = messagebox.askyesnocancel("HDL LabKit", self.t("Save changes to ", "是否保存修改？ ") +
                                          self.name, parent=self)
        return self.save() if answer else answer is False

    def switch(self, event):
        if self.files.curselection():
            name = self.files.get(self.files.curselection()[0])
            if name != self.name and self.proceed():
                self.show(name)
            self.refresh()

    def browse(self):
        path = filedialog.askopenfilename(parent=self, initialdir=self.folder,
                                          filetypes=[("Verilog", "*.v *.sv")])
        if path and self.proceed():
            try:
                name = Path(path).relative_to(self.folder).as_posix()
                projects.source(name)
                self.show(name)
            except ValueError as exc:
                self.error(exc)

    def new(self):
        name = simpledialog.askstring("Verilog", self.t("New file (.v or .sv)", "文件名 (.v 或 .sv)"),
                                      parent=self)
        if not name or not self.proceed():
            return
        try:
            projects.source(name)
            projects.save(self.folder, name, "", None)
            self.show(name)
            self.status.configure(text=self.t(
                "File created. Add it to sources in lab.json to compile it.",
                "已创建文件。请将文件名加入 lab.json 的 sources 后再编译。"))
        except (OSError, ValueError) as exc:
            self.error(exc)

    def finish(self):
        if self.proceed():
            if self.pending:
                self.after_cancel(self.pending)
            self.app.preferences()
            self.destroy()
            self.app.draw()
