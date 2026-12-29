"""Local Tk waveform window. No Tk objects cross the worker boundary."""
import queue
import threading
import tkinter as tk
from bisect import bisect_right

from .gui import palette
from .waveform import UNITS, display, read_vcd


def _load(source, stop, results):
    try:
        results.put(read_vcd(source, stop))
    except InterruptedError:
        if not stop.is_set():
            results.put(("Read interrupted", "读取中断"))
    except OSError:
        results.put(("Cannot read local VCD", "无法读取本地 VCD"))
    except ValueError as exc:
        results.put(("Invalid, changed or unsupported VCD", "无效、已更改或不支持的 VCD",
                     str(exc) if ":" not in str(exc) else ""))


class Viewer(tk.Toplevel):
    def __init__(self, parent, source, zh=False, dark=False):
        super().__init__(parent)
        self.title("HDL LabKit   /   VCD")
        self.geometry("1120x650")
        self.minsize(860, 530)
        self.zh, self.dark = zh, dark
        self.stop = threading.Event()
        self.results = queue.Queue()
        self.wave = None
        self.busy = True
        self.pending = None
        self.radix = 16
        self.search = tk.StringVar(self)
        self.search.trace_add("write", self.filter)
        self.status = tk.Label(self, text=self.t("Reading VCD…", "正在读取 VCD…"))
        self.status.pack(expand=True)
        tk.Button(self, text=self.t("Cancel", "取消"), command=self.destroy).pack(pady=24)
        threading.Thread(target=_load, args=(source, self.stop, self.results), daemon=True).start()
        self.pending = self.after(20, self.poll)

    def destroy(self):
        self.stop.set()
        if self.pending:
            self.after_cancel(self.pending)
        super().destroy()

    def t(self, en, zh):
        return zh if self.zh else en

    def poll(self):
        try:
            result = self.results.get_nowait()
        except queue.Empty:
            self.pending = self.after(20, self.poll)
            return
        self.pending = None
        self.busy = False
        if isinstance(result, tuple):
            self.status.configure(text=self.t(*result[:2]) + "\n" + " ".join(result[2:]))
            return
        self.wave = result
        self.unit = next((u for u in UNITS if result.time(result.end, u) >= 1), result.unit)
        self.selected = list(range(min(6, len(result.signals))))
        self.left = self.a = 0
        self.span = max(1, result.end)
        self.b = result.end
        self.build()

    def build(self, toggle=None):
        if toggle:
            setattr(self, toggle, not getattr(self, toggle))
        for child in self.winfo_children():
            child.destroy()
        c = self.c = palette(self.dark)
        self.configure(bg=c["bg"])
        bar = tk.Frame(self, bg=c["panel"], padx=12, pady=12)
        bar.pack(fill="x")

        def button(label, action, active=False):
            widget = tk.Button(bar, text=label, command=action, relief="flat", bd=0,
                               padx=10, pady=7, bg=c["tint" if active else "bg"],
                               fg=c["accent" if active else "ink"], cursor="hand2",
                               activebackground=c["button"], activeforeground=c["on"])
            widget.pack(side="left", padx=3)
            return widget

        tk.Label(bar, text=self.t("Waveforms", "数字波形"), font=("Helvetica", 14, "bold"),
                 bg=c["panel"], fg=c["accent"]).pack(side="left", padx=(4, 18))
        self.zoom_in = button("＋", lambda: self.zoom(1))
        button("−", lambda: self.zoom(-1))
        button("←", lambda: self.move(-1))
        button("→", lambda: self.move(1))
        button(self.t("Fit", "全览"), self.fit)
        for radix, name in [(2, "BIN"), (10, "DEC"), (16, "HEX")]:
            button(name, lambda r=radix: self.base(r), self.radix == radix)
        button(self.t("中文", "English"), lambda: self.build("zh"))
        button(self.t("Light", "浅色") if self.dark else self.t("Dark", "深色"),
               lambda: self.build("dark"))
        self.measure = tk.Label(self, bg=c["bg"], fg=c["ink"], anchor="w",
                                font=("Consolas", 12, "bold"))
        self.measure.pack(fill="x", padx=21, pady=12)
        side = tk.Frame(self, bg=c["panel"], padx=12, pady=12)
        side.pack(side="left", fill="y", padx=(14, 8), pady=(0, 14))
        self.count = tk.Label(side, bg=c["panel"], fg=c["soft"], anchor="w")
        self.count.pack(fill="x", pady=(0, 8))
        style = dict(bg=c["bg"], fg=c["ink"], relief="flat", highlightthickness=0)
        tk.Entry(side, textvariable=self.search, insertbackground=c["ink"],
                 width=22, **style).pack(fill="x", ipady=6)
        tk.Label(side, text=self.t("Click A  ·  Right click B", "左键 A  ·  右键 B"),
                 bg=c["panel"], fg=c["accent"]).pack(side="bottom", pady=(12, 0))
        horizontal = tk.Scrollbar(side, orient="horizontal")
        horizontal.pack(side="bottom", fill="x")
        scroll = tk.Scrollbar(side)
        scroll.pack(side="right", fill="y")
        self.listing = tk.Listbox(side, selectmode="multiple", exportselection=False,
                                  width=24, activestyle="none", selectbackground=c["tint"],
                                  selectforeground=c["accent"], yscrollcommand=scroll.set,
                                  xscrollcommand=horizontal.set, **style)
        self.listing.pack(fill="both", expand=True, pady=(10, 0))
        scroll.configure(command=self.listing.yview)
        horizontal.configure(command=self.listing.xview)
        self.listing.bind("<<ListboxSelect>>", self.choose)
        self.pan = tk.Scrollbar(self, orient="horizontal", command=self.scroll)
        self.pan.pack(side="bottom", fill="x", padx=(0, 14), pady=(0, 8))
        self.canvas = tk.Canvas(self, bg=c["panel"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=(0, 14), pady=(0, 14))
        self.canvas.bind("<Configure>", self.draw)
        self.canvas.bind("<Button-1>", lambda e: self.mark(e.x, "a"))
        self.canvas.bind("<Button-3>", lambda e: self.mark(e.x, "b"))
        self.canvas.bind("<Shift-Button-1>", lambda e: self.mark(e.x, "b"))
        self.filter()

    def base(self, radix):
        self.radix = radix
        self.build()

    def filter(self, *_):
        query = self.search.get().casefold()
        self.visible = [i for i, s in enumerate(self.wave.signals) if query in s.name.casefold()]
        self.listing.delete(0, "end")
        if self.visible:
            self.listing.insert("end", *(self.wave.signals[i].name for i in self.visible))
        self.sync()

    def sync(self):
        self.count.configure(text=self.t("Search signals", "搜索信号") +
                             f"    {len(self.selected)} / 8")
        self.listing.selection_clear(0, "end")
        for j, i in enumerate(self.visible):
            if i in self.selected:
                self.listing.selection_set(j)

    def choose(self, _):
        chosen = [self.visible[j] for j in self.listing.curselection()]
        keep = [i for i in self.selected if i not in self.visible or i in chosen]
        self.selected = (keep + [i for i in chosen if i not in keep])[:8]
        self.sync()
        self.draw()

    def fit(self):
        self.left, self.span = 0, max(1, self.wave.end)
        self.draw()

    def position(self, start, span):
        self.span = min(max(1, self.wave.end), max(1, span))
        self.left = max(0, min(start, self.wave.end - self.span))
        self.draw()

    def zoom(self, direction):
        span = max(1, self.span // 2) if direction > 0 else self.span * 2
        center = self.left + self.span // 2
        if direction > 0 and self.left < self.a < self.left + self.span:
            center = self.a
        self.position(center - span // 2, span)

    def move(self, direction):
        self.position(self.left + direction * max(1, self.span // 3), self.span)

    def scroll(self, action, value, *args):
        if action == "moveto":
            self.position(round(float(value) * self.wave.end), self.span)
        else:
            self.move(int(value))

    def mark(self, x, key):
        tick = self.left + ((x - self.origin) * self.span + self.width // 2) // self.width
        tick = min(self.wave.end, max(self.left, min(tick, self.left + self.span)))
        # Snap to a nearby visible edge within five pixels.
        edges = []
        for index in self.selected:
            times = self.wave.signals[index].times
            i = bisect_right(times, tick)
            edges.extend(t for t in times[max(0, i-1):i+1]
                         if self.left <= t <= self.left + self.span)
        if edges:
            near = min(edges, key=lambda t: abs(t - tick))
            if abs(near - tick) * self.width <= 5 * self.span:
                tick = near
        setattr(self, key, tick)
        self.draw()

    def x(self, tick):
        return self.origin + (tick - self.left) * self.width / self.span

    def label(self, tick):
        value = format(self.wave.time(tick, self.unit), "f")
        return value.rstrip("0").rstrip(".") if "." in value else value

    def draw(self, event=None):
        cv, c = self.canvas, self.c
        cv.delete("all")
        total = max(1, self.wave.end)
        self.pan.set(self.left / total, (self.left + self.span) / total)
        h = cv.winfo_height()
        self.origin = 157
        self.width = max(1, cv.winfo_width() - self.origin - 36)
        self.measure.configure(text=f"A  {self.label(self.a)} {self.unit}      "
                               f"B  {self.label(self.b)} {self.unit}      "
                               f"Δt  {self.label(abs(self.b-self.a))} {self.unit}")
        cv.create_text(14, 29, text=self.t("Signal  /  at B", "信号  /  B 处值"),
                       anchor="w", fill=c["soft"])
        # Prefer 1, 2, 5 times a power of ten in source ticks.
        spacing = max(75, len(self.label(self.left + self.span)) * 9 + 36)
        target = max(1, self.span // max(1, self.width // spacing))
        power = 10 ** (len(str(target)) - 1)
        step = next(n * power for n in (1, 2, 5, 10) if n * power >= target)
        first = self.left + (-self.left) % step
        for tick in range(first, self.left + self.span + 1, step):
            x = self.x(tick)
            cv.create_line(x, 47, x, h, fill=c["edge"], dash=(3, 4))
            cv.create_text(x, 29, text=f"{self.label(tick)} {self.unit}", fill=c["soft"])
        height = min(86, (h - 54) / max(1, len(self.selected)))
        for row, index in enumerate(self.selected):
            self.row(self.wave.signals[index], 52 + row * height, height)
        for tick, key, color in ((self.a, "A", c["warn"]), (self.b, "B", c["bad"])):
            if self.left <= tick <= self.left + self.span:
                x = self.x(tick)
                cv.create_text(x, 10, text=key, fill=color)
                cv.create_line(x, 43, x, h, fill=color, width=2)

    def row(self, signal, top, height):
        cv, c = self.canvas, self.c
        y, amp = top + height / 2, min(16, height / 4)
        cv.create_line(0, top, cv.winfo_width(), top, fill=c["edge"])
        name = signal.name
        value = display(signal.at(self.b), self.radix)
        cv.create_text(14, y-9, anchor="w", fill=c["ink"],
                       text=name if len(name) <= 17 else "…" + name[-16:])
        cv.create_text(14, y+9, anchor="w", fill=c["accent"],
                       text=value if len(value) <= 16 else value[:15] + "…")
        end = self.left + self.span
        start = bisect_right(signal.times, self.left)
        stop = bisect_right(signal.times, end)
        if stop - start > 300:
            # Bounded overview: mark occupied bins; do not invent sampled levels.
            for i in range(100):
                a = self.left + i * self.span // 100
                b = self.left + (i+1) * self.span // 100
                if bisect_right(signal.times, a) < bisect_right(signal.times, b):
                    cv.create_rectangle(self.x(a), y-amp, self.x(b), y+amp,
                                        fill=c["tint"], outline="")
            cv.create_text(self.origin + self.width/2, y, fill=c["accent"],
                           text=self.t("Activity · zoom for detail", "活动区 · 放大查看"))
            return
        tick = self.left
        previous = None
        for limit in [*signal.times[start:stop], end]:
            bits = signal.at(tick)
            color = c["bad"] if "X" in bits else c["warn"] if "Z" in bits else c["accent"]
            x, right = self.x(tick), self.x(limit)
            if signal.width == 1:
                level = y + {"0": amp, "1": -amp, "X": 0, "Z": 0}[bits]
                if previous is not None:
                    cv.create_line(x, previous, x, level, fill=color, width=2)
                cv.create_line(x, level, right, level, width=2, fill=color,
                               dash=(5, 3) if bits == "Z" else ())
                previous = level
                if bits in "01":
                    tick = limit
                    continue
            else:
                dx = min(5, (right-x)/2)
                cv.create_polygon(x, y, x+dx, y-amp, right-dx, y-amp, right, y,
                                  right-dx, y+amp, x+dx, y+amp, outline=color, fill=c["bg"])
            text = display(bits, self.radix)
            if bits[0] in "XZ" and len(set(bits)) == 1:
                text = bits[0]
            if right-x >= 10 * len(text) + 8:
                cv.create_text((x+right)/2, y if signal.width > 1 else y-10,
                               text=text, fill=color)
            tick = limit
