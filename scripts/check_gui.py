"""Exercise real Tk controls and real CLI subprocesses on a graphical display."""
import json
import shutil
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import tkinter as tk

from hdl_labkit import __version__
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


def check_editor(root, app, folder):
    with patch("tkinter.simpledialog.askinteger", return_value=None):
        app.new_lab()
    original = app.selected
    with patch("tkinter.simpledialog.askinteger", return_value=1), \
            patch("tkinter.simpledialog.askstring", return_value="classroom"), \
            patch("tkinter.filedialog.askdirectory", return_value=str(folder)):
        app.new_lab()
    root.update()
    assert app.selected != original and not app.trust.get()
    editor = app.editor
    assert editor.name == "compare4.v" and editor.gutter.find_all()
    assert editor.text.tag_ranges("keyword")
    editor.style("dark")
    editor.style("zh")
    editor.text.insert("end", "// unsaved")
    with patch("tkinter.messagebox.askyesnocancel", return_value=None):
        editor.finish()
    assert editor.winfo_exists() and editor.dirty()
    with patch("tkinter.messagebox.askyesnocancel", return_value=False):
        editor.files.selection_clear(0, "end")
        editor.files.selection_set(0)
        editor.files.event_generate("<<ListboxSelect>>")
        root.update()
    assert editor.name == "lab.json"
    config = json.loads(editor.content())
    config.update(timeout=20, name="Comparator")
    editor.text.delete("1.0", "end")
    editor.text.insert("1.0", json.dumps(config))
    assert editor.save()
    with patch("tkinter.simpledialog.askstring", return_value="notes.sv"):
        editor.new()
    assert editor.name == "notes.sv"
    editor.text.insert("end", "// additional source")
    assert editor.save()
    editor.finish()
    assert app.timeout.get() == "20" and app.lab_name == "Comparator"
    app.run_button.invoke()
    assert app.error and not app.report
    app.trust.set(True)
    app.run_button.invoke()
    wait(root, app)
    assert app.report["status"] == "pass"
    app.edit_button.invoke()
    editor = app.editor
    assert not app.trust.get()
    good = editor.content()
    editor.text.delete("1.0", "end")
    editor.text.insert("1.0", good.replace("a > b", "a >= b"))
    with patch("tkinter.messagebox.askyesnocancel", return_value=True):
        editor.finish()
    assert not app.report
    app.trust.set(True)
    app.run_button.invoke()
    wait(root, app)
    assert app.report["status"] == "fail"
    app.edit_button.invoke()
    editor = app.editor
    assert editor.name == "tb.v" and editor.text.index("insert") == "22.0"
    with patch("tkinter.filedialog.askopenfilename",
               return_value=str(app.selected.parent / "compare4.v")):
        editor.browse()
    editor.text.delete("1.0", "end")
    editor.text.insert("1.0", good)
    assert editor.save()
    editor.finish()
    target = folder / "repaired.vcd"
    with patch("tkinter.filedialog.asksaveasfilename", return_value=str(target)):
        app.choose_output()
    app.trust.set(True)
    app.run_button.invoke()
    wait(root, app)
    app.show("json")
    assert json.loads(app.console.get("1.0", "end"))["status"] == "pass"
    app.wave_button.invoke()
    wait(root, app.wave)
    assert app.wave.wave.time(app.wave.wave.end, "ns") == 256 and app.wave.canvas.find_all()
    app.wave.destroy()
    with patch("tkinter.filedialog.askopenfilename", return_value=str(app.selected)), \
            patch("tkinter.simpledialog.askstring", return_value="copy"), \
            patch("tkinter.filedialog.askdirectory", return_value=str(folder)):
        app.new_lab(True)
    assert not app.trust.get() and not app.report
    app.editor.finish()
    app.scan(folder)
    wait(root, app)
    assert {"classroom", "copy"} <= {path.parent.name for path in app.labs}
    print("Tk editor: create, edit, trust, PASS/FAIL/repair, JSON, viewer, import, rescan OK")


def exercise(root, folder):
    app = Workbench(root, folder)
    wait(root, app)
    assert app.selected is None
    expected = "v" + __version__
    assert any(isinstance(w, tk.Label) and w["text"] == expected
               for frame in root.winfo_children() for w in frame.winfo_children()), expected
    print("Displayed GUI version matches module", expected)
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
    check_editor(root, app, folder)
    print("Tk scan, trust, timeout, languages, themes, log, JSON, VCD, PASS/FAIL/ERROR OK")


if __name__ == "__main__":
    window = tk.Tk()
    callback_errors = []
    window.report_callback_exception = lambda kind, exc, tb: callback_errors.append(kind.__name__)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            exercise(window, Path(tmp).resolve())
    finally:
        window.destroy()
    assert not callback_errors, callback_errors
