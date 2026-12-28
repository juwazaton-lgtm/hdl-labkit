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
