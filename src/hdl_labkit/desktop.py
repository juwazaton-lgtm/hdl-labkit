"""Tk-independent controls for the optional local desktop app."""
import json
import os
import shutil
import stat
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from .vcd import _check_directories, _is_reparse_point, check_destination

# Keep the CLI import independent of the selected lab and any files beside it.
PACKAGE_ROOT = Path(__file__).resolve().parents[1]
WINDOW_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def local(path: Path) -> Path:
    if ".." in path.parts or (os.name == "nt" and (
        path.drive.startswith("\\") or (path.anchor and not path.is_absolute())
        or any(":" in p for p in path.parts if p != path.anchor)
    )):
        raise ValueError(f"Expected a local path without traversal: {path}")
    return path.absolute()


def regular(path: Path):
    _check_directories(path.parent)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or _is_reparse_point(info):
        raise ValueError(f"Expected a regular file without links: {path}")
    return info


def discover(folder: Path) -> list[Path]:
    """Read names only. Never follow symlinks or Windows junctions."""
    root = local(folder)
    _check_directories(root)
    found = []
    pending = [root]
    while pending:
        directory = pending.pop()
        try:
            entries = list(directory.iterdir())
        except OSError:
            if directory == root:
                raise
            continue
        for entry in entries:
            if entry.name.startswith("."):
                continue
            try:
                info = entry.lstat()
            except OSError:
                continue
            if _is_reparse_point(info):
                continue
            if stat.S_ISDIR(info.st_mode):
                pending.append(entry)
            elif stat.S_ISREG(info.st_mode) and entry.name == "lab.json":
                found.append(entry)
    return sorted(found, key=lambda p: str(p).casefold())


def tool_environment():
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PYTHONUTF8"] = "1"
    paths = [p for p in env.get("PATH", "").split(os.pathsep) if Path(p).is_absolute()]
    env["PATH"] = os.pathsep.join(paths)
    if os.name == "nt":
        env["NoDefaultCurrentDirectoryInExePath"] = "1"
        env["PATHEXT"] = ".EXE"
    return env


def tools():
    # Search explicit directories only, including on Python 3.10 for Windows.
    paths = tool_environment()["PATH"].split(os.pathsep)
    result = {}
    for name in ("iverilog", "vvp", "gtkwave"):
        exe = name + (".exe" if os.name == "nt" else "")
        result[name] = next((str(Path(p) / exe) for p in paths
                             if p and shutil.which(str(Path(p) / exe))), None)
    return result


def simulate(manifest: Path, timeout: int, output: Path | None, *, trusted: bool) -> dict:
    if not trusted:
        raise PermissionError("Confirm that the local HDL is trusted.")
    if not 1 <= timeout <= 300:
        raise ValueError("Timeout must be 1–300 seconds.")
    manifest = local(manifest)
    regular(manifest)
    if manifest.name != "lab.json":
        raise ValueError("Select a lab.json file.")
    args = [sys.executable, "-m", "hdl_labkit", "run", str(manifest),
            "--json", "--timeout", str(timeout)]
    if output is not None:
        output = local(output)
        if output.suffix.lower() != ".vcd":
            raise ValueError("Use a new .vcd file.")
        check_destination(output)
        args.extend(["--vcd", str(output)])

    # The CLI enforces the per-stage timeouts and no-clobber export contract.
    proc = subprocess.run(args, cwd=PACKAGE_ROOT, env=tool_environment(),
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=2 * timeout + 30, creationflags=WINDOW_FLAGS)
    try:
        report = json.loads(proc.stdout)
    except ValueError as exc:
        raise ValueError(proc.stderr.strip() or "CLI returned invalid JSON.") from exc
    expected = {0: "pass", 1: "fail", 2: "error"}.get(proc.returncode)
    if (not isinstance(report, dict) or report.get("schema_version") != 1
            or not expected or report.get("status") != expected
            or report.get("exit_code") != proc.returncode
            or not all(isinstance(report.get(k), str)
                       for k in ("phase", "message", "stdout", "stderr"))
            or report.get("vcd") != (str(output) if output and expected == "pass" else None)):
        raise ValueError("Unexpected CLI JSON v1 report.")
    return report


@dataclass(frozen=True)
class Trace:
    path: Path
    identity: tuple

    @classmethod
    def exported(cls, path: Path):
        path = local(path)
        info = regular(path)
        if path.suffix.lower() != ".vcd" or not info.st_size or info.st_nlink != 1:
            raise ValueError("Expected a nonempty, unlinked VCD file.")
        return cls(path, (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns))

    def open(self):
        viewer = tools()["gtkwave"]
        if not viewer:
            raise FileNotFoundError("GTKWave was not found on PATH.")
        if Trace.exported(self.path) != self:
            raise ValueError("The exported waveform has changed.")
        return subprocess.Popen([viewer, str(self.path)], cwd=PACKAGE_ROOT,
                                env=tool_environment(), creationflags=WINDOW_FLAGS)
