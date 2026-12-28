"""Headless tests for GUI discovery, tool invocation and the JSON bridge."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hdl_labkit import desktop, gui

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
HAS_ICARUS = shutil.which("iverilog") and shutil.which("vvp")


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.lab = self.root / "lab & test" / "lab.json"
        self.lab.parent.mkdir()
        self.lab.write_text('{"top":"tb","sources":["tb.v"],"vcd":"trace.vcd"}')
        self.out = self.root / "wave & signal.vcd"


class Controls(Workspace):
    def test_scan_is_recursive_and_never_runs_hdl(self):
        with patch("subprocess.run") as run:
            self.assertEqual(desktop.discover(self.root), [self.lab])
            new = self.root / "new" / "nested" / "lab.json"
            new.parent.mkdir(parents=True)
            new.touch()
            (self.root / "other.json").touch()
            (self.root / ".git").mkdir()
            (self.root / ".git" / "lab.json").touch()
            self.assertEqual(desktop.discover(self.root), [self.lab, new])
            run.assert_not_called()

    def test_untrusted_and_invalid_inputs_do_not_start_processes(self):
        self.out.write_text("keep")
        with patch("subprocess.run") as run:
            with self.assertRaises(PermissionError):
                desktop.simulate(self.lab, 15, None, trusted=False)
            for timeout in (0, 301):
                with self.assertRaises(ValueError):
                    desktop.simulate(self.lab, timeout, None, trusted=True)
            for path in (self.out, self.root / "wrong.txt", self.root / ".." / "other.vcd"):
                with self.assertRaises((OSError, ValueError)):
                    desktop.simulate(self.lab, 2, path, trusted=True)
            with self.assertRaises(ValueError):
                desktop.discover(self.root / "..")
            run.assert_not_called()
        self.assertEqual(self.out.read_text(), "keep")

    def test_arguments_are_separate_and_reports_checked(self):
        with patch("subprocess.run") as run:
            for stdout in ("no JSON", "[]", '{"status":"pass","schema_version":2}',
                           '{"status":"pass","schema_version":1,"exit_code":1}'):
                run.return_value = subprocess.CompletedProcess([], 0, stdout, "")
                with self.assertRaises(ValueError):
                    desktop.simulate(self.lab, 4, self.out, trusted=True)
            args = run.call_args.args[0]
            self.assertEqual(args, [sys.executable, "-m", "hdl_labkit", "run", str(self.lab),
                                    "--json", "--timeout", "4", "--vcd", str(self.out)])
            self.assertFalse(run.call_args.kwargs.get("shell", False))
            self.assertNotEqual(run.call_args.kwargs["cwd"], self.lab.parent)

    def test_missing_tools(self):
        with patch.dict(os.environ, {"PATH": ""}):
            self.assertFalse(any(desktop.tools().values()))
            report = desktop.simulate(self.lab_with_source(), 3, None, trusted=True)
        self.assertEqual((report["status"], report["phase"]), ("error", "setup"))

    def lab_with_source(self):
        (self.lab.parent / "tb.v").write_text("module tb; endmodule")
        return self.lab

    def test_missing_tk_has_an_actionable_exit(self):
        with patch.object(gui, "tk", None), patch("sys.stderr") as stderr:
            self.assertEqual(gui.main(), 2)
            self.assertIn("Tkinter", str(stderr.write.call_args_list))

    def test_viewer_is_optional_and_rejects_changed_file(self):
        self.out.write_text("trace")
        trace = desktop.Trace.exported(self.out)
        with patch("subprocess.Popen") as popen, patch.object(desktop, "tools") as tools:
            tools.return_value = {"gtkwave": None}
            with self.assertRaises(FileNotFoundError):
                trace.open()
            popen.assert_not_called()
            tools.return_value = {"gtkwave": "viewer with spaces"}
            trace.open()
            self.assertEqual(popen.call_args.args[0], ["viewer with spaces", str(self.out)])
            self.assertFalse(popen.call_args.kwargs.get("shell", False))
            self.out.write_text("replaced trace")
            with self.assertRaises(ValueError):
                trace.open()
            popen.assert_called_once()

    def test_manifest_cannot_escape_lab(self):
        (self.root / "external.v").touch()
        self.lab.write_text(json.dumps({"top": "tb", "sources": ["../external.v"]}))
        report = desktop.simulate(self.lab, 15, None, trusted=True)
        self.assertEqual((report["status"], report["phase"]), ("error", "manifest"))

    def test_directory_and_manifest_links(self):
        if os.name == "nt":
            import _winapi
            junction = self.root / "alias"
            _winapi.CreateJunction(str(self.lab.parent), str(junction))
            self.assertEqual(desktop.discover(self.root), [self.lab])
            with self.assertRaises(ValueError):
                desktop.simulate(junction / "lab.json", 4, None, trusted=True)
            return
        (self.root / "loop").symlink_to(self.root, target_is_directory=True)
        indirect = self.root / "lab.json"
        indirect.symlink_to(self.lab)
        self.assertEqual(desktop.discover(self.root), [self.lab])
        with self.assertRaises(ValueError):
            desktop.simulate(indirect, 4, None, trusted=True)


@unittest.skipUnless(HAS_ICARUS, "Icarus unavailable")
class LiveRuns(Workspace):
    def test_bundled_examples_with_and_without_waveforms(self):
        labs = desktop.discover(EXAMPLES)
        self.assertTrue(labs)
        for lab in labs:
            with self.subTest(lab=lab.parent.name):
                report = desktop.simulate(lab, 15, None, trusted=True)
                self.assertNotIn("vcd", report)
                self.assertEqual(report["status"], "pass")
                target = self.root / f"{lab.parent.name} & output.vcd"
                exported = desktop.simulate(lab, 15, target, trusted=True)
                self.assertIn("LABKIT_PASS", exported["stdout"].splitlines())
                self.assertEqual(desktop.Trace.exported(Path(exported["vcd"])).path, target)
                self.assertIn(b"$dumpvars", target.read_bytes())

    def test_fail_and_timeout_never_offer_a_trace(self):
        for code, status, phase in [
            ("module tb; wire x = ; endmodule", "fail", "compile"),
            ('module tb; initial $fatal(1, "wrong"); endmodule', "fail", "simulate"),
            ("module tb; always #1; endmodule", "error", "simulate"),
        ]:
            with self.subTest(code=code):
                (self.lab.parent / "tb.v").write_text(code)
                report = desktop.simulate(self.lab, 1, self.out, trusted=True)
                self.assertEqual((report["status"], report["phase"]), (status, phase))
                self.assertNotIn("vcd", report)
                self.assertFalse(self.out.exists())
                if status == "error":
                    self.assertIn("timed out", report["message"])
