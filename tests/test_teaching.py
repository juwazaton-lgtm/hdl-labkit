"""Real CLI regressions for the teaching examples, including faulty circuits."""
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
RENDER = runpy.run_path(str(ROOT / "scripts" / "render_waveforms.py"))["render"]
# A single change to a temporary DUT should make its own testbench fail.
FAULTS = {
    "full_adder": ("propagate ^ cin", "propagate | cin"),
    "mux4": ("? data[3] : data[2]", "? data[2] : data[3]"),
    "shift_register": ("else if (enable)", "else if (1'b1)"),
    "clock_divider": ("DIVISOR / 2 - 1", "DIVISOR / 2"),
    "pwm": ("phase} < active_duty", "phase} <= active_duty"),
}


@unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "Icarus unavailable")
class TeachingLabs(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name).resolve()

    def invoke(self, folder, target, expected_code):
        result = subprocess.run(
            [sys.executable, "-m", "hdl_labkit", "run", folder / "lab.json",
             "--json", "--vcd", target],
            text=True, capture_output=True, timeout=45,
        )
        self.assertEqual(result.returncode, expected_code, result)
        self.assertEqual(result.stderr, "")
        data = json.loads(result.stdout)
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(data["phase"], "simulate")
        self.assertEqual(data["exit_code"], expected_code)
        return data

    def test_teaching_figures_match_real_vcd(self):
        for lab in ("half_adder", "counter", *FAULTS):
            with self.subTest(lab=lab):
                folder = EXAMPLES / lab
                target = self.work / f"{lab}.vcd"
                report = self.invoke(folder, target, 0)
                self.assertEqual(report["status"], "pass")
                self.assertIn("LABKIT_PASS", report["stdout"].splitlines())
                self.assertEqual(RENDER(lab, target),
                                 (folder / "waveform.svg").read_text(encoding="utf-8"))

    def check_fault(self, lab, old, new):
        copy = Path(tempfile.mkdtemp(dir=self.work)) / lab
        shutil.copytree(EXAMPLES / lab, copy)
        path = copy / f"{lab}.v"
        source = path.read_text(encoding="utf-8")
        self.assertEqual(source.count(old), 1)
        path.write_text(source.replace(old, new), encoding="utf-8")
        target = self.work / f"{lab}.vcd"
        report = self.invoke(copy, target, 1)
        self.assertEqual(report["status"], "fail")
        self.assertIn("FATAL:", report["stdout"] + report["stderr"])
        self.assertNotIn("LABKIT_PASS", report["stdout"])
        self.assertNotIn("vcd", report)
        self.assertFalse(target.exists())
        return report

    def test_each_bench_rejects_a_faulty_dut(self):
        for lab, fault in FAULTS.items():
            with self.subTest(lab=lab):
                self.check_fault(lab, *fault)

    def test_invalid_divisors(self):
        for divisor in (0, 1):
            with self.subTest(divisor=divisor):
                report = self.check_fault("clock_divider", "DIVISOR = 6", f"DIVISOR = {divisor}")
                self.assertIn("DIVISOR must be at least 2", report["stdout"])


if __name__ == "__main__":
    unittest.main()
