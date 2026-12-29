"""Exercise real Tk controls and real CLI subprocesses on a graphical display."""
import json
import shutil
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import tkinter as tk

from hdl_labkit.gui import Workbench


def wait(root, app):
    limit = time.monotonic() + 45
    while app.busy:
        root.update()
        if time.monotonic() >= limit:
            raise TimeoutError(app.busy)
        time.sleep(0.01)
    root.update()


def check_viewer(root, app, trace):
    app.wave_button.invoke()
    view = app.wave
    wait(root, view)
    assert view.wave and view.dark and view.zh
    assert view.canvas.find_all()
    view.search.set("no match")
    assert not view.visible
    view.search.set("tb.count")
    assert view.listing.size() == 1
    view.listing.selection_clear(0)
    view.listing.event_generate("<<ListboxSelect>>")
    root.update()
    assert view.visible[0] not in view.selected
    view.listing.selection_set(0)
    view.listing.event_generate("<<ListboxSelect>>")
    root.update()
    assert view.visible[0] in view.selected
    for button, tick in [(1, 45000), (3, 65000)]:
        view.canvas.event_generate(f"<Button-{button}>", x=round(view.x(tick)), y=70)
    root.update()
    assert (view.a, view.b) == (45000, 65000), (view.a, view.b)
    assert "Δt  20 ns" in view.measure["text"]
    view.zoom_in.invoke()
    assert view.span == 40000
    view.move(1)
    assert view.left > 25000
    view.fit()
    assert view.span == 80000 and view.left == 0
    view.base(10)
    view.build("zh")
    view.build("dark")
    root.update()
    assert not view.zh and not view.dark and view.radix == 10
    app.show("log")
    assert view.winfo_exists()
    view.destroy()
    with patch("tkinter.filedialog.askopenfilename", return_value=""):
        app.open_vcd()
    assert app.wave is view
    with patch("tkinter.filedialog.askopenfilename", return_value=str(trace)):
        app.open_vcd()
    wait(root, app.wave)
    assert app.wave.wave.end == 80000
    app.wave.destroy()
    app.waveform(trace)
    app.wave.destroy()
    assert app.wave.stop.is_set()
    bad = trace.with_name("bad.vcd")
    bad.write_bytes(b"broken")
    app.waveform(bad)
    wait(root, app.wave)
    assert app.wave.wave is None and app.wave.status["text"]
    app.wave.destroy()
    print("Tk viewer: export, selection, cursors, zoom, pan, theme, reopen, cancel, error OK")


def exercise(root, folder):
    app = Workbench(root, folder)
    wait(root, app)
    assert app.selected is None
    example = Path(__file__).resolve().parents[1] / "examples" / "counter"
    lab = folder / "new lab"
    shutil.copytree(example, lab)
    app.scan(folder)
    wait(root, app)
    assert app.selected == lab / "lab.json"
    app.run_button.invoke()
    assert app.error and not app.report
    app.trust.set(True)
    app.timeout.set("301")
    app.run_button.invoke()
    assert app.error and not app.busy
    app.timeout.set("15")
    trace = folder / "counter.vcd"
    with patch("tkinter.filedialog.asksaveasfilename", return_value=str(trace)):
        app.choose_output()
    app.run_button.invoke()
    assert app.busy == "running"
    root.after(0, app.language)
    root.after(0, app.theme)
    wait(root, app)
    assert app.zh and app.dark
    assert app.trace and app.trace.path == trace, (app.error, app.report)
    assert app.output is None
    assert "LABKIT_PASS" in app.console.get("1.0", "end")
    app.show("json")
    assert '"status": "pass"' in app.console.get("1.0", "end")
    check_viewer(root, app, trace)
    with patch("tkinter.filedialog.askopenfilename", return_value=str(lab / "lab.json")):
        app.choose_file()
    assert not app.trust.get() and not app.trace and not app.report

    for source, status in [("module tb; wire x = ; endmodule", "fail"),
                           ("module tb; always #1; endmodule", "error")]:
        (lab / "tb.v").write_text(source, encoding="utf-8")
        app.timeout.set("1")
        app.trust.set(True)
        app.run_button.invoke()
        wait(root, app)
        assert app.report and app.report["status"] == status, (app.error, app.report)
        assert app.trace is None
    # Use actual list selections and the same button as a desktop user.
    app.scan(example.parent)
    wait(root, app)
    expected = {"half_adder", "counter", "fsm", "full_adder", "mux4",
                "shift_register", "clock_divider", "pwm"}
    assert {p.parent.name for p in app.labs} == expected and len(app.labs) == len(expected)
    for index, path in enumerate(app.labs):
        root.update_idletasks()  # The JSON tab rebuilt the list widget.
        app.listing.selection_clear(0, "end")
        app.listing.selection_set(index)
        app.listing.event_generate("<<ListboxSelect>>")
        wait(root, app)
        assert app.selected == path and not app.trust.get()
        app.timeout.set("15")
        target = folder / (path.parent.name + " output.vcd")
        with patch("tkinter.filedialog.asksaveasfilename", return_value=str(target)):
            app.choose_output()
        app.trust.set(True)
        app.run_button.invoke()
        wait(root, app)
        assert app.report and app.report["status"] == "pass", (path, app.error, app.report)
        assert "LABKIT_PASS" in app.console.get("1.0", "end")
        app.show("json")
        report = json.loads(app.console.get("1.0", "end"))
        assert report["schema_version"] == 1 and report["exit_code"] == 0
        assert Path(report["vcd"]) == target == app.trace.path
        assert b"$dumpvars" in target.read_bytes()
        print(path.parent.name, "Tk PASS, JSON v1, VCD bytes", target.stat().st_size)
    print("Tk scan, trust, timeout, languages, themes, log, JSON, VCD, PASS/FAIL/ERROR OK")


if __name__ == "__main__":
    window = tk.Tk()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            exercise(window, Path(tmp).resolve())
    finally:
        window.destroy()
