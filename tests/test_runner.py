import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/half_adder"
COUNTER = EXAMPLE.parent / "counter"


class RunnerTests(unittest.TestCase):
    def invoke(self, *args, env=None):
        # The isolated wheel test ignores PYTHONUTF8, but its CLI child may inherit it.
        child_env = dict(os.environ if env is None else env, PYTHONIOENCODING="utf-8")
        return subprocess.run(
            [sys.executable, "-m", "hdl_labkit", *args],
            capture_output=True, encoding="utf-8", timeout=20, env=child_env,
        )

    def assert_failure(self, result, code, diagnostic):
        self.assertEqual(result.returncode, code, result)
        self.assertIn(diagnostic, result.stderr)
        self.assertNotIn("LABKIT_PASS", result.stdout.splitlines())

    def assert_json(self, result, code, status, phase):
        self.assertEqual(result.returncode, code, result)
        self.assertEqual(result.stderr, "")
        self.assertEqual(len(result.stdout.splitlines()), 1, result)
        data = json.loads(result.stdout)
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(data["exit_code"], result.returncode)
        self.assertEqual(data["status"], status)
        self.assertEqual(data["phase"], phase)
        for key in ("message", "stdout", "stderr"):
            self.assertIsInstance(data[key], str)
        self.assertEqual(bool(data["message"]), code != 0)
        return data


class EnvironmentTests(RunnerTests):
    def test_empty_path(self):
        env = dict(os.environ, PATH="")
        doctor = self.invoke("doctor", env=env)
        self.assertEqual(doctor.returncode, 2)
        self.assertIn("iverilog: not found", doctor.stdout)
        self.assertIn("vvp: not found", doctor.stdout)
        result = self.invoke("run", EXAMPLE / "lab.json", env=env)
        self.assert_failure(result, 2, "Icarus Verilog is required")

    def test_json_missing_tools(self):
        result = self.invoke("run", EXAMPLE / "lab.json", "--json", env=dict(os.environ, PATH=""))
        data = self.assert_json(result, 2, "error", "setup")
        self.assertIn("Icarus Verilog is required", data["message"])

    def test_json_missing_manifest(self):
        result = self.invoke("run", EXAMPLE / "missing.json", "--json")
        data = self.assert_json(result, 2, "error", "manifest")
        self.assertIn("Invalid lab", data["message"])


@unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "Icarus unavailable")
class IcarusTests(RunnerTests):
    def run_fixture(self, source, *, half_adder=False, timeout=5, json_output=False):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "fixture.v").write_text(source, encoding="utf-8")
            sources = ["fixture.v"]
            if half_adder:
                shutil.copyfile(EXAMPLE / "tb.v", root / "tb.v")
                sources.append("tb.v")
            manifest = root / "lab.json"
            manifest.write_text(json.dumps({"top": "tb", "sources": sources}))
            args = ["run", manifest, "--timeout", str(timeout)]
            if json_output:
                args.append("--json")
            return self.invoke(*args)

    def test_broken_half_adder(self):
        result = self.run_fixture("""
            module half_adder(input wire a, b, output wire sum, carry);
                assign sum = a | b;
                assign carry = a & b;
            endmodule
        """, half_adder=True)
        self.assert_failure(result, 1, "Simulation failed")
        self.assertIn("a=1 b=1 expected=10 got=11", result.stdout + result.stderr)

    def test_syntax_error(self):
        result = self.run_fixture("module tb; wire x = ; endmodule")
        self.assert_failure(result, 1, "Compilation failed")
        self.assertIn("syntax error", result.stderr.lower())

    def test_simulation_timeout(self):
        result = self.run_fixture("""
            module tb;
                initial begin
                    $display("LABKIT_PASS");
                    forever #1;
                end
            endmodule
        """, timeout=1)
        self.assert_failure(result, 2, "Simulation timed out")

    def test_fatal_after_marker(self):
        result = self.run_fixture("""
            module tb;
                initial begin
                    $display("LABKIT_PASS");
                    $fatal(1, "late failure");
                end
            endmodule
        """)
        self.assert_failure(result, 1, "Simulation failed")
        self.assertIn("late failure", result.stdout + result.stderr)

    def test_synchronous_counter(self):
        result = self.invoke("run", COUNTER / "lab.json")
        self.assertEqual(result.returncode, 0, result)
        self.assertIn("LABKIT_PASS", result.stdout.splitlines())

    def test_counter_json(self):
        result = self.invoke("run", COUNTER / "lab.json", "--json")
        data = self.assert_json(result, 0, "pass", "simulate")
        self.assertIn("LABKIT_PASS", data["stdout"].splitlines())

    def test_json_compile_error(self):
        result = self.run_fixture("module tb; wire x = ; endmodule", json_output=True)
        data = self.assert_json(result, 1, "fail", "compile")
        self.assertIn("syntax error", data["stderr"].lower())
        self.assertIn("Compilation failed", data["message"])

    def test_json_simulation_error(self):
        result = self.run_fixture("""
            module tb;
                initial begin
                    $display("LABKIT_PASS");
                    $fatal(1, "late failure");
                end
            endmodule
        """, json_output=True)
        data = self.assert_json(result, 1, "fail", "simulate")
        self.assertIn("late failure", data["stdout"] + data["stderr"])
        self.assertNotIn("LABKIT_PASS", data["stdout"].splitlines())

    def test_json_timeout(self):
        result = self.run_fixture("module tb; initial forever #1; endmodule",
                                  timeout=1, json_output=True)
        data = self.assert_json(result, 2, "error", "simulate")
        self.assertIn("Simulation timed out", data["message"])

    def test_json_arbitrary_output(self):
        result = self.run_fixture(r"""
            module tb;
                initial begin
                    $display("{\"status\":\"fail\"}");
                    $display("line one\nline two\tend%c", 8'hff);
                    $fdisplay(32'h80000002, "stderr diagnostic");
                    $display("LABKIT_PASS");
                    $finish;
                end
            endmodule
        """, json_output=True)
        data = self.assert_json(result, 0, "pass", "simulate")
        self.assertIn('{"status":"fail"}', data["stdout"])
        self.assertIn("line one\nline two\tend", data["stdout"])
        self.assertIn("stderr diagnostic", data["stderr"])


class WaveformTests(RunnerTests):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.dest = self.root / "my result.vcd"
        self.scratch = self.root / "scratch"
        self.scratch.mkdir()
        self.fsm = EXAMPLE.parent / "fsm/lab.json"

    def export(self, lab, *args):
        env = dict(os.environ, TMPDIR=str(self.scratch), TEMP=str(self.scratch), TMP=str(self.scratch))
        result = self.invoke("run", lab, "--vcd", self.dest, *args, env=env)
        self.assertEqual(list(self.scratch.iterdir()), [])
        return result


class WaveformConfigTests(WaveformTests):
    def test_existing_destination(self):
        self.dest.write_bytes(b"keep")
        data = self.assert_json(self.export(self.fsm, "--json"), 2, "error", "export")
        self.assertNotIn("vcd", data)
        self.assertEqual(self.dest.read_bytes(), b"keep")

    def test_missing_or_unsafe_declaration(self):
        (self.root / "tb.v").touch()
        lab = self.root / "lab.json"
        for fields in ({}, {"vcd": "../outside.vcd"}):
            lab.write_text(json.dumps({"top": "tb", "sources": ["tb.v"], **fields}))
            self.assert_json(self.export(lab, "--json"), 2, "error", "manifest")
            self.assertFalse(self.dest.exists())


@unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "Icarus unavailable")
class RealWaveformTests(WaveformTests):
    def fixture(self, finish, declared="traces/actual.vcd"):
        lab = self.root / "lab.json"
        lab.write_text(json.dumps({"top": "tb", "sources": ["tb.v"], "vcd": declared}))
        (self.root / "tb.v").write_text("""
            module tb;
                reg a = 0;
                initial begin
                    $dumpfile("traces/actual.vcd");
                    $dumpvars(0, tb);
                    #1 a = 1;
                    #1 $dumpflush;
                    $display("LABKIT_PASS");
                    %s
                end
            endmodule
        """ % finish)
        return lab

    def test_platform_temp_alias(self):
        real = self.root / "real"
        real.mkdir()
        alias = self.root / "alias"
        if os.name == "nt":
            # A directory junction works without the symlink privilege.
            subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", "alias", "real"],
                           cwd=self.root, capture_output=True, check=True)
        else:
            alias.symlink_to(real, target_is_directory=True)

        self.scratch = alias
        self.assert_json(self.export(self.fsm, "--json"), 0, "pass", "simulate")
        self.assertTrue(self.dest.is_file())
        self.dest = alias / "escape.vcd"
        self.assert_json(self.export(self.fsm, "--json"), 2, "error", "export")
        self.assertFalse((real / "escape.vcd").exists())

    def test_fsm_default(self):
        result = self.invoke("run", self.fsm, "--json")
        data = self.assert_json(result, 0, "pass", "simulate")
        self.assertNotIn("vcd", data)
        self.assertNotIn("VCD info", data["stdout"])

    def test_fsm_json_and_pulses(self):
        data = self.assert_json(self.export(self.fsm, "--json"), 0, "pass", "simulate")
        self.assertEqual(data["vcd"], str(self.dest))
        text = self.dest.read_text()
        header, changes = text.split("$enddefinitions $end")
        self.assertIn("$timescale", header)
        self.assertIn("1ps", header)
        self.assertIn("$dumpvars", changes)
        signal = next(line.split()[3] for line in header.splitlines()
                      if line.startswith("$var ") and line.split()[4] == "detected")
        pulses = []
        time = None
        for line in changes.splitlines():
            if line.startswith("#"):
                time = int(line[1:])
            elif line == "1" + signal:
                pulses.append(time)
        self.assertEqual(pulses, [35000, 55000, 165000])

    def test_other_example_dumps(self):
        for example in (EXAMPLE, COUNTER):
            with self.subTest(example=example.name):
                self.dest = self.root / (example.name + ".vcd")
                result = self.export(example / "lab.json")
                self.assertEqual(result.returncode, 0, result)
                self.assertIn(b"$dumpvars", self.dest.read_bytes())

    def test_text_and_nested_path(self):
        result = self.export(self.fixture("$finish;"))
        self.assertEqual(result.returncode, 0, result)
        self.assertIn("LABKIT_PASS", result.stdout.splitlines())
        self.assertIn(b"$enddefinitions $end", self.dest.read_bytes())

    def test_missing_artifact_does_not_guess(self):
        lab = self.fixture("$finish;", "traces/missing.vcd")
        self.assert_failure(self.export(lab), 2, "Cannot export VCD")
        data = self.assert_json(self.export(lab, "--json"), 2, "error", "export")
        self.assertNotIn("vcd", data)
        self.assertNotIn("LABKIT_PASS", data["stdout"].splitlines())
        self.assertFalse(self.dest.exists())

    def test_compile_failure_no_export(self):
        lab = self.fixture("wire = ;")
        data = self.assert_json(self.export(lab, "--json"), 1, "fail", "compile")
        self.assertNotIn("vcd", data)
        self.assertFalse(self.dest.exists())

    def test_failed_simulation_discards_dump(self):
        lab = self.fixture('$fatal(1, "late failure");')
        data = self.assert_json(self.export(lab, "--json"), 1, "fail", "simulate")
        self.assertNotIn("vcd", data)
        self.assertIn("late failure", data["stdout"] + data["stderr"])
        self.assertFalse(self.dest.exists())

    def test_timeout_discards_dump(self):
        lab = self.fixture("forever #1;")
        result = self.export(lab, "--timeout", "1", "--json")
        data = self.assert_json(result, 2, "error", "simulate")
        self.assertIn("timed out", data["message"])
        self.assertNotIn("vcd", data)
        self.assertFalse(self.dest.exists())
