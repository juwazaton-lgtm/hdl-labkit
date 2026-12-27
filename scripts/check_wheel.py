"""Verify a local build without publishing or importing from the checkout."""
import json
import os
import platform
import subprocess
import sys
import tempfile
import unittest
import venv
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
NEW_LABS = ("full_adder", "mux4", "shift_register", "clock_divider", "pwm")
LABS = ("half_adder", "counter", "fsm", *NEW_LABS)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def check_metadata(wheel):
    with ZipFile(wheel) as archive:
        name, = [n for n in archive.namelist() if n.endswith(".dist-info/METADATA")]
        metadata = BytesParser().parsebytes(archive.read(name))
        for key, expected in {
            "Name": "hdl-labkit", "Requires-Python": ">=3.10",
            "License-Expression": "MIT", "License-File": "LICENSE",
            "Description-Content-Type": "text/markdown",
        }.items():
            require(metadata[key] == expected, f"Unexpected {key}: {metadata[key]}")
        require(not metadata.get_all("Requires-Dist"), "Unexpected runtime dependency")
        license_path = name.removesuffix("METADATA") + "licenses/LICENSE"
        license_text = archive.read(license_path).decode().splitlines()
        require(license_text == (ROOT / "LICENSE").read_text(encoding="utf-8").splitlines(),
                "Wheel does not contain the repository license")
        print(f"{wheel.name}: metadata and MIT license OK", flush=True)
        return metadata["Version"]


def verify(wheel, work):
    version = check_metadata(wheel)
    venv.create(work / "env", with_pip=True)
    windows = os.name == "nt"
    scripts = work / "env" / ("Scripts" if windows else "bin")
    python = scripts / ("python.exe" if windows else "python")
    cli = scripts / ("hdl-labkit.exe" if windows else "hdl-labkit")
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PYTHONNOUSERSITE"] = "1"

    def run(*args, capture=False):
        result = subprocess.run(args, cwd=work, env=env, text=True,
                                capture_output=capture, timeout=180)
        if result.returncode and capture:
            print(result.stdout, result.stderr, file=sys.stderr)
        result.check_returncode()
        return result.stdout

    run(python, "-m", "pip", "install", "--no-index", "--no-deps", wheel)
    run(python, "-m", "pip", "check")
    installed = run(python, "-I", "-c", "import hdl_labkit; print(hdl_labkit.__version__)",
                    capture=True).strip()
    require(installed == version, f"Installed version {installed} differs from {version}")

    # Fail before unittest discovery if either simulator tool is missing.
    run(cli, "doctor")
    run("iverilog", "-V")
    run("vvp", "-V")
    for lab in LABS:
        manifest = ROOT / "examples" / lab / "lab.json"
        text = run(cli, "run", manifest, capture=True)
        require("LABKIT_PASS" in text.splitlines(), f"{lab}: {text}")
        plain = json.loads(run(cli, "run", manifest, "--json", capture=True))
        target = f"{lab} trace.vcd"
        report = json.loads(run(cli, "run", manifest, "--json", "--vcd", target, capture=True))
        expected = {"schema_version": 1, "exit_code": 0, "status": "pass",
                    "phase": "simulate", "vcd": target}
        require(expected.items() <= report.items(), f"{lab}: {report}")
        require("vcd" not in plain and all(plain.get(k) == expected[k] for k in expected if k != "vcd"),
                f"{lab}: unexpected JSON without export: {plain}")
        trace = work / target
        with trace.open("rb") as stream:
            header = stream.read(65536)
        require(all(token in header for token in (b"$var ", b"$enddefinitions $end", b"$dumpvars")),
                f"{lab}: invalid waveform")
        print(f"{lab}: text, JSON v1, VCD OK ({trace.stat().st_size} bytes)", flush=True)

    run(python, "-I", Path(__file__).resolve(), "--suite")


def run_suite():
    # Called by the isolated interpreter that has the candidate installed.
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    require(result.testsRun > 0 and result.wasSuccessful(), "Installed package tests failed")
    for test, reason in result.skipped:
        require(os.name == "nt" and test.id().endswith(".test_symlink_escapes")
                and "Windows privileges" in reason, f"Unexpected skip: {test} ({reason})")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"suite={result.testsRun} tests, {len(result.skipped)} skipped", file=output)


if __name__ == "__main__":
    if sys.argv[1:] == ["--suite"]:
        run_suite()
        sys.exit(0)
    print(platform.platform(), sys.version, flush=True)
    wheels = list((ROOT / "dist").glob("*.whl"))
    require(len(wheels) == 1, "Build exactly one wheel in dist/ first")
    with tempfile.TemporaryDirectory() as directory:
        verify(wheels[0], Path(directory).resolve(strict=True))
