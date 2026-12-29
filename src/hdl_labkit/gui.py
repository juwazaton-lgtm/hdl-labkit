"""Optional Tk desktop for HDL LabKit. Run with python -m hdl_labkit.gui."""
import json
import platform
import queue
import sys
import threading
import time
from pathlib import Path

from . import __version__, desktop, projects

# Import Tk only for the desktop command. Headless builds can use the full CLI.
try:
    import tkinter as tk
    from tkinter import filedialog
except ImportError:
    tk = None


TEXT = {
    "labs": ("Lab library", "实验库"),
    "scan": ("Choose folder", "选择目录"),
    "refresh": ("Rescan", "重新扫描"),
    "file": ("Open lab.json", "打开 lab.json"),
    "env": ("Environment", "运行环境"),
    "check": ("Check", "检测"),
    "optional": ("Optional", "可选"),
    "missing": ("Missing", "未找到"),
    "not_ready": ("Check PATH for iverilog and vvp, then restart.", "请检查 PATH 中的 iverilog 和 vvp，然后重启。"),
    "tools": ("Python 3.10+ and both Icarus tools are required.",
              "需要 Python 3.10+ 及两个 Icarus 工具。"),
    "empty": ("Choose a folder or open lab.json", "请选择实验目录或打开 lab.json"),
    "timeout": ("Timeout per stage (s)", "每阶段超时（秒）"),
    "save": ("Export VCD…", "导出 VCD…"),
    "none": ("No export selected", "未选择导出文件"),
    "next": ("Next run without VCD", "下次运行默认不导出"),
    "clear": ("Clear", "清除"),
    "run": ("Run simulation", "运行仿真"),
    "trust": ("I trust this local HDL and its sources", "我信任此本地 HDL 及其源文件"),
    "unsafe": ("No sandbox. Review the sources first.", "无沙箱隔离，请先检查源文件。"),
    "viewer": ("Open in GTKWave", "用 GTKWave 打开"),
    "unavailable": ("GTKWave is optional. Use View trace for the built-in viewer.",
                    "GTKWave 为可选工具。点击“查看波形”可使用内置查看器。"),
    "running": ("Simulating…", "正在仿真…"),
    "scanning": ("Scanning…", "正在扫描…"),
    "wait": ("Wait for the current task to finish before closing.", "请等待当前任务结束再关闭窗口。"),
    "idle": ("Ready", "就绪"),
    "select": ("Select a trusted lab to begin.", "请选择可信实验。"),
    "ready": ("Confirm trust, then run to see the testbench output.",
              "确认信任后运行仿真，即可查看自检输出。"),
    "log": ("Simulation log", "仿真日志"),
    "json": ("JSON report", "JSON 报告"),
    "phase": ("Stage", "阶段"),
    "code": ("Exit code", "退出码"),
    "elapsed": ("Elapsed", "用时"),
    "timeout_error": ("Enter a timeout from 1 to 300 seconds.", "超时时间请输入 1 至 300 秒。"),
    "trusted": ("Confirm trust before running.", "请先确认信任此实验。"),
    "light": ("Light mode", "浅色模式"),
    "dark": ("Dark mode", "深色模式"),
    "local": ("LOCAL SIMULATOR", "本地仿真工作台"),
    "exported": ("Waveform saved", "波形已保存"),
}


def palette(dark):
    if dark:
        return dict(bg="#0c1321", panel="#141f30", edge="#2b394d", ink="#eff5ff",
                    soft="#a6b6cb", accent="#74ded2", tint="#163d42", button="#28bcad",
                    on="#052526", good="#54e0ab", bad="#ff8795", warn="#ffc26a")
    return dict(bg="#f3f6fa", panel="#ffffff", edge="#d6dfeb", ink="#15253b",
                soft="#50647c", accent="#006e68", tint="#dff5f1", button="#007770",
                on="#ffffff", good="#087550", bad="#bd2741", warn="#955400")


class Workbench:
    def __init__(self, root, folder=None):
        self.root = root
        self.editor = None
        self.lab_name = None
        self.icon = tk.PhotoImage(master=root, width=32, height=32)
        self.icon.put("#007770", to=(0, 0, 32, 32))
        for rect in [(4, 18, 11, 21), (9, 9, 12, 21), (10, 9, 19, 12),
                     (17, 9, 20, 24), (19, 21, 25, 24), (23, 14, 26, 24), (25, 14, 29, 17)]:
            self.icon.put("white", to=rect)
        root.iconphoto(True, self.icon)
        root.title("HDL LabKit")
        root.geometry("1100x730")
        root.minsize(930, 650)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Control-Return>", lambda _: self.run())
        root.bind("<Control-o>", lambda _: self.choose_file() if not self.busy else None)
        self.zh = False
        self.dark = False
        self.folder = None
        self.labs = []
        self.selected = self.output = self.trace = self.report = None
        self.busy = self.error = self.notice = ""
        self.elapsed = None
        self.tab = "log"
        self.timeout = tk.StringVar(root, "15")
        self.trust = tk.BooleanVar(root, False)
        self.events = queue.Queue()
        self.viewers = []
        self.environment = desktop.tools()
        self.draw()
        default = Path.cwd() / "examples"
        if folder is not None or default.is_dir():
            self.scan(folder if folder is not None else default)

    def t(self, key):
        return TEXT[key][int(self.zh)]

    def box(self, parent, color="panel", border=False):
        return tk.Frame(parent, bg=self.c[color], highlightthickness=int(border),
                        highlightbackground=self.c["edge"])

    def label(self, parent, text, size=10, ink="ink", bold=False, **kw):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=self.c[ink],
                        font=(self.font, size, "bold" if bold else "normal"),
                        anchor="w", bd=0, **kw)

    def button(self, parent, text, command, *, enabled=True, primary=False,
               active=False, lock=True):
        enabled = enabled and not (lock and self.busy)
        bg = "button" if primary and enabled else "tint" if active else "bg"
        fg = "on" if primary and enabled else "accent" if active else "ink"
        return tk.Button(parent, text=text, command=command, relief="flat", bd=0,
                         bg=self.c[bg], fg=self.c[fg], activebackground=self.c["tint"],
                         activeforeground=self.c["accent"], disabledforeground=self.c["soft"],
                         state="normal" if enabled else "disabled", cursor="hand2" if enabled else "",
                         font=(self.font, 10, "bold" if primary or active else "normal"),
                         padx=15 if primary else 10, pady=8, highlightthickness=0)

    def draw(self):
        self.c = palette(self.dark)
        self.font = ("Microsoft YaHei UI" if self.zh else "Segoe UI") if sys.platform == "win32" else "TkDefaultFont"
        for widget in self.root.winfo_children():
            if not isinstance(widget, tk.Toplevel):
                widget.destroy()
        self.root.configure(bg=self.c["bg"])
        header = self.box(self.root)
        header.pack(fill="x")
        logo = tk.Canvas(header, width=40, height=40, bg=self.c["button"], highlightthickness=0)
        logo.pack(side="left", padx=(24, 12), pady=15)
        logo.create_line(6, 24, 13, 24, 13, 12, 23, 12, 23, 28, 28, 28,
                         28, 18, 35, 18, fill=self.c["on"], width=3)
        self.label(header, "HDL LabKit", 16, bold=True).pack(side="left")
        self.label(header, self.t("local"), 9, "soft", True).pack(side="left", padx=18)
        self.button(header, self.t("light" if self.dark else "dark"), self.theme,
                    lock=False).pack(side="right", padx=(8, 24))
        self.button(header, "English" if self.zh else "中文", self.language,
                    lock=False).pack(side="right")
        self.label(header, "v" + __version__, 10, "soft").pack(side="right", padx=18)
        self.button(header, "打开 VCD…" if self.zh else "Open VCD…",
                    self.open_vcd, lock=False).pack(side="right")
        body = self.box(self.root, "bg")
        body.pack(fill="both", expand=True, padx=22, pady=20)
        sidebar = self.box(body, border=True)
        sidebar.pack(side="left", fill="y", padx=(0, 18))
        sidebar.configure(width=277)
        sidebar.pack_propagate(False)
        self.library(sidebar)
        main = self.box(body, "bg")
        main.pack(fill="both", expand=True)
        self.controls(main)
        self.results(main)

    def library(self, bar):
        title = self.box(bar)
        title.pack(fill="x", padx=16, pady=(16, 10))
        self.label(title, self.t("labs"), 14, bold=True).pack(side="left")
        self.label(title, str(len(self.labs)), 11, "accent", True).pack(side="right")
        actions = self.box(bar)
        actions.pack(fill="x", padx=16)
        self.button(actions, self.t("scan"), self.choose_folder).pack(side="left")
        self.button(actions, self.t("refresh"), lambda: self.scan(self.folder),
                    enabled=bool(self.folder)).pack(side="right")
        self.button(bar, self.t("file"), self.choose_file, active=True).pack(fill="x", padx=16, pady=10)
        row = self.box(bar)
        row.pack(fill="x", padx=16, pady=(0, 6))
        self.button(row, "新建" if self.zh else "New", self.new_lab).pack(side="left")
        self.button(row, "导入" if self.zh else "Import",
                    lambda: self.new_lab(True)).pack(side="left", padx=4)
        self.edit_button = self.button(row, "编辑" if self.zh else "Edit",
                                       self.edit_lab, enabled=bool(self.selected))
        self.edit_button.pack(side="right")
        tools = self.box(bar)
        tools.pack(side="bottom", fill="x", padx=16, pady=(8, 16))
        self.box(tools, "edge").pack(fill="x", ipady=1, pady=(0, 12))
        title = self.box(tools)
        title.pack(fill="x", pady=(0, 5))
        self.label(title, self.t("env"), 12, bold=True).pack(side="left")
        self.button(title, self.t("check"), self.check).pack(side="right")
        for name, path in [("Python", platform.python_version()), *self.environment.items()]:
            row = self.box(tools)
            row.pack(fill="x", pady=3)
            self.label(row, "GTKWave" if name == "gtkwave" else name).pack(side="left")
            value = path if name == "Python" else "OK" if path else self.t(
                "optional" if name == "gtkwave" else "missing")
            self.label(row, value, 10, "good" if path else "warn", True).pack(side="right")
        self.label(tools, self.t("tools"), 9, "soft", wraplength=232, justify="left").pack(fill="x", pady=(6, 0))
        frame = self.box(bar)
        frame.pack(fill="both", expand=True, padx=16, pady=(4, 0))
        scroll = tk.Scrollbar(frame)
        self.listing = tk.Listbox(frame, bg=self.c["panel"], fg=self.c["ink"],
                                  selectbackground=self.c["tint"], selectforeground=self.c["accent"],
                                  relief="flat", bd=0, highlightthickness=0, activestyle="none",
                                  exportselection=False, font=(self.font, 12), yscrollcommand=scroll.set)
        scroll.configure(command=self.listing.yview)
        scroll.pack(side="right", fill="y")
        self.listing.pack(fill="both", expand=True)
        for i, path in enumerate(self.labs):
            name = path.parent
            if self.folder and name != self.folder and name.is_relative_to(self.folder):
                name = name.relative_to(self.folder)
            self.listing.insert("end", "  " + str(name))
            if path == self.selected:
                self.listing.selection_set(i)
                self.listing.see(i)
        if self.busy:
            self.listing.configure(state="disabled")
        self.listing.bind("<<ListboxSelect>>", self.pick)

    def controls(self, main):
        card = self.box(main, border=True)
        card.pack(fill="x")
        top = self.box(card)
        top.pack(fill="x", padx=20, pady=(15, 2))
        self.run_button = self.button(top, self.t("running" if self.busy == "running" else "run"),
                                      self.run, primary=True, enabled=bool(self.selected))
        self.run_button.pack(side="right")
        name = (self.lab_name or self.selected.parent.name) if self.selected else self.t("empty")
        self.label(top, name, 17 if self.selected else 12, bold=True).pack(side="left", fill="x", expand=True)
        self.path_label(card, self.selected or self.folder or "lab.json").pack(fill="x", padx=20, pady=(1, 12))
        settings = self.box(card)
        settings.pack(fill="x", padx=20, pady=5)
        self.label(settings, self.t("timeout"), 10, "soft").pack(side="left")
        tk.Entry(settings, textvariable=self.timeout, width=5, justify="center",
                 font=(self.font, 11), bg=self.c["bg"], fg=self.c["ink"],
                 insertbackground=self.c["ink"], relief="flat", highlightthickness=1,
                 highlightbackground=self.c["edge"], state="disabled" if self.busy else "normal"
                 ).pack(side="left", padx=(8, 20), ipady=5)
        self.button(settings, self.t("save"), self.choose_output, enabled=bool(self.selected)).pack(side="left")
        if self.output:
            self.button(settings, self.t("clear"), self.clear_output).pack(side="right")
        self.path_label(settings, self.output or self.t("next" if self.trace else "none")).pack(side="left", fill="x", expand=True, padx=8)
        safety = self.box(card)
        safety.pack(fill="x", padx=17, pady=(10, 15))
        tk.Checkbutton(safety, variable=self.trust, text=self.t("trust"), bg=self.c["panel"],
                       fg=self.c["ink"], activebackground=self.c["panel"], activeforeground=self.c["accent"],
                       selectcolor=self.c["panel"], font=(self.font, 10), highlightthickness=0,
                       state="normal" if self.selected and not self.busy else "disabled"
                       ).pack(side="left")
        self.label(safety, self.t("unsafe"), 9, "soft").pack(side="right")

    def path_label(self, parent, path):
        # A read-only field keeps long paths selectable and horizontally scrollable.
        field = tk.Entry(parent, bd=0, highlightthickness=0, font=(self.font, 10),
                         readonlybackground=self.c["panel"], fg=self.c["soft"], width=1)
        field.insert(0, str(path))
        field.configure(state="readonly")
        field.xview_moveto(1)
        return field

    def results(self, main):
        card = self.box(main, border=True)
        card.pack(fill="both", expand=True, pady=(16, 0))
        report = self.report or {}
        state = "error" if self.error else report.get("status", "idle")
        status = self.t(self.busy) if self.busy else self.t("idle") if state == "idle" else state.upper()
        color = {"pass": "good", "fail": "bad", "error": "warn"}.get(state, "accent")
        row = self.box(card)
        row.pack(fill="x", padx=20, pady=(15, 10))
        self.label(row, status, 16, color, True).pack(side="left", padx=(0, 20))
        self.button(row, self.t("viewer"), self.open_viewer,
                    enabled=bool(self.trace and self.environment["gtkwave"]),
                    active=bool(self.trace)).pack(side="right")
        if report:
            for key, value in (("phase", report["phase"]), ("code", report["exit_code"]),
                               ("elapsed", f"{self.elapsed:.2f} s")):
                self.label(row, f"{self.t(key)}  {value}", 10, "soft").pack(side="left", padx=8)
        if self.trace:
            saved = self.box(card)
            saved.pack(fill="x", padx=20, pady=(0, 6))
            self.wave_button = self.button(saved, "查看波形" if self.zh else "View trace",
                                           lambda: self.waveform(self.trace), active=True)
            self.wave_button.pack(side="right")
            self.label(saved, self.t("exported"), 10, "good", True).pack(side="left")
            self.path_label(saved, self.trace.path).pack(side="left", fill="x", expand=True, padx=8)
        message = self.notice
        if not message and not all(self.environment[name] for name in ("iverilog", "vvp")):
            message = self.t("not_ready")
        if not message and self.trace and not self.environment["gtkwave"]:
            message = self.t("unavailable")
        if message:
            self.label(card, message, 10, "warn", wraplength=600, justify="left").pack(fill="x", padx=20)
        tabs = self.box(card)
        tabs.pack(fill="x", padx=20, pady=(4, 10))
        for key in ("log", "json"):
            self.button(tabs, self.t(key), lambda k=key: self.show(k), lock=False,
                        enabled=key == "log" or bool(report), active=self.tab == key
                        ).pack(side="left", padx=(0, 6))
        pane = self.box(card, "bg")
        pane.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        scroll = tk.Scrollbar(pane)
        self.console = tk.Text(pane, wrap="char", height=4, width=1, relief="flat",
                               background=self.c["bg"], foreground=self.c["ink"],
                               font=("Consolas" if sys.platform == "win32" else "Courier", 11),
                               yscrollcommand=scroll.set, padx=14, pady=12)
        scroll.configure(command=self.console.yview)
        scroll.pack(side="right", fill="y")
        self.console.pack(fill="both", expand=True)
        if self.tab == "json" and report:
            self.console.insert("end", json.dumps(report, indent=2, ensure_ascii=False))
        elif report:
            for field in ("message", "stdout", "stderr"):
                if report[field]:
                    self.console.tag_configure(field, foreground=self.c["warn" if field != "stdout" else "accent"])
                    self.console.insert("end", f"[{field}]\n", field)
                    self.console.insert("end", report[field].rstrip() + "\n\n")
        else:
            self.console.insert("end", self.error or self.t(self.busy or ("ready" if self.selected else "select")))
        self.console.configure(state="disabled")

    def theme(self):
        self.dark = not self.dark
        self.draw()

    def language(self):
        self.zh = not self.zh
        self.draw()

    def show(self, key):
        self.tab = key
        self.draw()

    def check(self):
        self.environment = desktop.tools()
        self.notice = ""
        self.draw()

    def choose_folder(self):
        name = filedialog.askdirectory(parent=self.root, mustexist=True)
        if name:
            self.scan(Path(name))

    def new_lab(self, importing=False):
        from .editor import create
        create(self, importing)

    def edit_lab(self):
        from .editor import open_editor
        open_editor(self)

    def preferences(self):
        self.lab_name = None
        self.timeout.set("15")
        if self.selected:
            try:
                doc = projects.settings(self.selected)
                self.lab_name = doc.get("name")
                self.timeout.set(str(doc.get("timeout", 15)))
            except (ValueError, OSError):
                pass  # Validation errors are reported on edit or run.

    def choose_file(self):
        name = filedialog.askopenfilename(parent=self.root, filetypes=[("lab.json", "lab.json")])
        if name:
            path = Path(name)
            if path not in self.labs:
                self.labs.append(path)
            self.select(path)

    def choose_output(self):
        name = filedialog.asksaveasfilename(parent=self.root, filetypes=[("VCD", "*.vcd")],
                                            defaultextension=".vcd", confirmoverwrite=False,
                                            initialfile=self.selected.parent.name + ".vcd")
        if name:
            self.output = Path(name)
            self.reset_results()
            self.draw()

    def clear_output(self):
        self.output = None
        self.reset_results()
        self.draw()

    def pick(self, event):
        if not self.busy and event.widget is self.listing and event.widget.curselection():
            path = self.labs[event.widget.curselection()[0]]
            if path != self.selected:
                self.select(path)

    def select(self, path):
        self.selected = path
        self.preferences()
        self.output = None
        self.trust.set(False)
        self.reset_results()
        self.draw()

    def reset_results(self):
        self.report = self.trace = None
        self.error = self.notice = ""
        self.tab = "log"

    def scan(self, folder):
        if self.busy:
            return
        self.folder = folder.absolute()
        self.selected = self.output = None
        self.labs = []
        self.trust.set(False)
        self.start("scanning", desktop.discover, self.folder)

    def run(self):
        if self.busy or not self.selected:
            return
        self.reset_results()
        if not self.trust.get():
            self.error = self.t("trusted")
        elif not self.timeout.get().isascii() or not self.timeout.get().isdigit() or len(self.timeout.get()) > 3:
            self.error = self.t("timeout_error")
        elif not 1 <= int(self.timeout.get()) <= 300:
            self.error = self.t("timeout_error")
        if self.error:
            self.draw()
            return
        self.environment = desktop.tools()
        self.start("running", projects.run, self.selected, int(self.timeout.get()),
                   self.output, trusted=self.trust.get())

    def start(self, kind, function, *args, **kwargs):
        self.reset_results()
        self.busy = kind
        self.started = time.monotonic()
        self.draw()

        def worker():
            try:
                self.events.put((function(*args, **kwargs), None))
            except Exception as exc:
                self.events.put((None, str(exc) or type(exc).__name__))

        threading.Thread(target=worker, daemon=True).start()
        self.root.after(50, self.poll)

    def poll(self):
        try:
            value, error = self.events.get_nowait()
        except queue.Empty:
            self.root.after(50, self.poll)
            return
        kind, self.busy = self.busy, ""
        self.notice = ""
        if error:
            self.error = error
        elif kind == "scanning":
            self.labs = value
            self.selected = value[0] if value else None
            self.preferences()
        else:
            self.report = value
            self.elapsed = time.monotonic() - self.started
            if value.get("vcd"):
                self.output = None
                try:
                    self.trace = desktop.Trace.exported(Path(value["vcd"]))
                except (OSError, ValueError) as exc:
                    self.notice = str(exc)
        self.draw()

    def open_vcd(self):
        name = filedialog.askopenfilename(parent=self.root, filetypes=[("VCD", "*.vcd")])
        if name:
            self.waveform(Path(name))

    def waveform(self, source):
        from .viewer import Viewer
        self.wave = Viewer(self.root, source, self.zh, self.dark)

    def open_viewer(self):
        if self.trace and not self.busy:
            try:
                self.viewers = [p for p in self.viewers if p.poll() is None]
                self.viewers.append(self.trace.open())
                self.notice = ""
            except (OSError, ValueError) as exc:
                self.notice = str(exc)
            self.draw()

    def close(self):
        if self.editor and self.editor.winfo_exists():
            self.editor.finish()
            if self.editor.winfo_exists():
                return
        if self.busy:
            self.notice = self.t("wait")
            self.draw()
        else:
            self.root.destroy()


def main():
    if tk is None:
        print("Tkinter unavailable. Install Python with Tcl/Tk support or use hdl-labkit.",
              file=sys.stderr)
        return 2
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        print(f"Cannot start Tk. Check the graphical display and Tcl/Tk installation: {exc}",
              file=sys.stderr)
        return 2
    Workbench(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
