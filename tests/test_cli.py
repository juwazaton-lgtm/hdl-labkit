import json
import io
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from hdl_labkit.cli import load_lab, run_lab

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/half_adder/lab.json"


class ManifestTests(unittest.TestCase):
    def test_example(self):
        top, sources = load_lab(EXAMPLE)
        self.assertEqual(top, "tb")
        self.assertEqual(len(sources), 2)

    def test_path_escape_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "outside.v").touch()
            (root / "lab").mkdir()
            manifest = root / "lab/lab.json"
            manifest.write_text(json.dumps({"top":"tb","sources":["../outside.v"]}))
            with self.assertRaises(ValueError):
                load_lab(manifest)

    @patch("hdl_labkit.cli.shutil.which", return_value=None)
    def test_missing_tool(self, which):
        self.assertEqual(run_lab(EXAMPLE, 5), 2)

    @patch("hdl_labkit.cli.shutil.which", side_effect=["/mock/iverilog", "/mock/vvp"])
    @patch("hdl_labkit.cli.subprocess.run")
    def test_pass(self, run, which):
        run.side_effect = [
            subprocess.CompletedProcess([], 0),
            subprocess.CompletedProcess([], 0, "LABKIT_PASS\n", ""),
        ]
        self.assertEqual(run_lab(EXAMPLE, 5), 0)

    @patch("hdl_labkit.cli.shutil.which", side_effect=["/mock/iverilog", "/mock/vvp"])
    @patch("hdl_labkit.cli.subprocess.run")
    def test_missing_success_marker(self, run, which):
        run.side_effect = [
            subprocess.CompletedProcess([], 0),
            subprocess.CompletedProcess([], 0, "done\n", ""),
        ]
        self.assertEqual(run_lab(EXAMPLE, 5), 1)

    @patch("hdl_labkit.cli.shutil.which", side_effect=["/mock/iverilog", "/mock/vvp"])
    @patch("hdl_labkit.cli.subprocess.run", side_effect=subprocess.TimeoutExpired("iverilog", 5))
    def test_compile_timeout(self, run, which):
        with patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertEqual(run_lab(EXAMPLE, 5), 2)
        self.assertIn("Compilation timed out", errors.getvalue())
        run.assert_called_once()

    @patch("hdl_labkit.cli.shutil.which", side_effect=["/mock/iverilog", "/mock/vvp"])
    @patch("hdl_labkit.cli.subprocess.run", side_effect=PermissionError("access denied"))
    def test_launch_error(self, run, which):
        with patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertEqual(run_lab(EXAMPLE, 5), 2)
        self.assertIn("access denied", errors.getvalue())
        run.assert_called_once()

    @patch("hdl_labkit.cli.shutil.which", side_effect=["/mock/iverilog", "/mock/vvp"])
    @patch("hdl_labkit.cli.subprocess.run")
    def test_json_compiler_marker_cannot_pass_simulation(self, run, which):
        run.side_effect = [
            subprocess.CompletedProcess([], 0, "LABKIT_PASS\n", "build warning\n"),
            subprocess.CompletedProcess([], 0, "done\n", "runtime warning\n"),
        ]
        with patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(run_lab(EXAMPLE, 5, json_output=True), 1)
        data = json.loads(output.getvalue())
        self.assertEqual(data["status"], "fail")
        self.assertEqual(data["phase"], "simulate")
        self.assertEqual(data["stderr"], "build warning\nruntime warning\n")

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "Icarus unavailable")
    def test_real_example(self):
        self.assertEqual(run_lab(EXAMPLE, 5), 0)


if __name__ == "__main__":
    unittest.main()
