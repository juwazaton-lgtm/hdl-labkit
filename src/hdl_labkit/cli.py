"""Initial Icarus Verilog runner for trusted local labs."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from .vcd import check_destination, declared_path, export_vcd


def load_lab(path: Path) -> tuple[str, list[Path]]:
    top, sources, _ = _load_manifest(path)
    return top, sources


def _load_manifest(path: Path) -> tuple[str, list[Path], object]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise ValueError("Manifest must be a JSON object")
    top = doc.get("top")
    if not isinstance(top, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_$]*", top):
        raise ValueError("Expected a valid Verilog top module name")
    root = path.resolve().parent
    entries = doc.get("sources")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected a nonempty sources array")
    sources = []
    for entry in entries:
        if not isinstance(entry, str) or not entry or Path(entry).is_absolute():
            raise ValueError("Source paths must be relative")
        source = (root / entry).resolve()
        if not source.is_relative_to(root) or not source.is_file():
            raise ValueError(f"Missing or out-of-lab source: {entry}")
        sources.append(source)
    return top, sources, doc.get("vcd")


@dataclass
class RunResult:
    exit_code: int
    phase: str
    message: str = ""
    stdout: str = ""
    stderr: str = ""

    def emit(self, json_output: bool, vcd: Path | None = None) -> int:
        if json_output:
            status = {0: "pass", 1: "fail", 2: "error"}[self.exit_code]
            payload = {"schema_version": 1, "status": status, **asdict(self)}
            if vcd is not None and self.exit_code == 0:
                payload["vcd"] = str(vcd)
            print(json.dumps(payload))
        else:
            if self.stdout:
                print(self.stdout, end="")
            if self.stderr:
                print(self.stderr, end="", file=sys.stderr)
            if self.message:
                print(self.message, file=sys.stderr)
        return self.exit_code


def _without_pass(output: str) -> str:
    # A testbench can print a pass marker before a later $fatal.
    return "".join(line for line in output.splitlines(keepends=True)
                   if line.rstrip("\r\n") != "LABKIT_PASS")


def _execute(manifest: Path, timeout: int, capture_build: bool, vcd: Path | None) -> RunResult:
    try:
        top, sources, declaration = _load_manifest(manifest)
        waveform = declared_path(declaration) if vcd is not None else None
    except (OSError, ValueError) as error:
        return RunResult(2, "manifest", f"Invalid lab: {error}")
    stdout = stderr = ""
    phase = "export"
    try:
        if vcd is not None:
            check_destination(vcd)
        phase = "setup"
        compiler, simulator = shutil.which("iverilog"), shutil.which("vvp")
        if not compiler or not simulator:
            message = "Icarus Verilog is required: install iverilog and ensure vvp is on PATH."
            return RunResult(2, phase, message)

        # Canonicalize only the OS temporary base, before creating our private
        # directory. Keep all manifest and destination components unmodified.
        temp_base = Path(tempfile.gettempdir()).resolve(strict=True)
        with tempfile.TemporaryDirectory(prefix="hdl-labkit-", dir=temp_base) as temp:
            binary = Path(temp) / "lab.vvp"
            command = [simulator, str(binary)]
            if waveform is not None:
                phase = "export"
                (Path(temp) / waveform).parent.mkdir(parents=True, exist_ok=True)
                command.extend(["-vcd", "+labkit_vcd"])

            phase = "compile"
            # Text mode streams compiler diagnostics directly, as before.
            build = subprocess.run(
                [compiler, "-g2012", "-s", top, "-o", str(binary), *map(str, sources)],
                cwd=temp, timeout=timeout, check=False,
                capture_output=capture_build, text=True, errors="replace",
            )
            if capture_build:
                stdout, stderr = build.stdout, build.stderr
            if build.returncode:
                return RunResult(1, phase, "Compilation failed.", stdout, stderr)

            phase = "simulate"
            result = subprocess.run(command, cwd=temp, timeout=timeout,
                                    capture_output=True, text=True, errors="replace", check=False)
            stdout += _without_pass(result.stdout) if result.returncode else result.stdout
            stderr += result.stderr
            if result.returncode or "LABKIT_PASS" not in result.stdout.splitlines():
                message = "Simulation failed or did not emit LABKIT_PASS."
                return RunResult(1, phase, message, stdout, stderr)
            if vcd is not None and waveform is not None:
                phase = "export"
                export_vcd(Path(temp) / waveform, vcd)
            return RunResult(0, "simulate", stdout=stdout, stderr=stderr)
    except subprocess.TimeoutExpired:
        stage = "Compilation" if phase == "compile" else "Simulation"
        return RunResult(2, phase, f"{stage} timed out after {timeout} s.", stdout, stderr)
    except (OSError, ValueError) as error:
        if phase == "export":
            return RunResult(2, phase, f"Cannot export VCD: {error}", _without_pass(stdout), stderr)
        return RunResult(2, phase, f"Could not finish run: {error}", stdout, stderr)


def run_lab(manifest: Path, timeout: int, *, json_output: bool = False, vcd: Path | None = None) -> int:
    return _execute(manifest, timeout, json_output, vcd).emit(json_output, vcd)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check a trusted local HDL lab")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Check simulator availability")
    run = commands.add_parser("run", help="Compile and run a lab manifest")
    run.add_argument("manifest", type=Path)
    run.add_argument("--timeout", type=int, default=15, help="Seconds per stage")
    run.add_argument("--json", action="store_true", help="Print one JSON result instead of text")
    run.add_argument("--vcd", type=Path, metavar="FILE", help="Export the declared waveform to a new file")
    args = parser.parse_args(argv)
    if args.command == "doctor":
        found = [shutil.which(name) for name in ("iverilog", "vvp")]
        for name, path in zip(("iverilog", "vvp"), found):
            print(f"{name}: {path or 'not found'}")
        return 0 if all(found) else 2
    if not 1 <= args.timeout <= 300:
        parser.error("--timeout must be between 1 and 300")
    return run_lab(args.manifest, args.timeout, json_output=args.json, vcd=args.vcd)


if __name__ == "__main__":
    raise SystemExit(main())
