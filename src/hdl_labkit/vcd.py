"""Opt-in VCD export for trusted local simulations."""
import ntpath
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path, PureWindowsPath


def _reserved(name: str) -> bool:
    if hasattr(ntpath, "isreserved"):
        return ntpath.isreserved(name)
    return PureWindowsPath(name).is_reserved()


def declared_path(value: object) -> Path:
    """Accept portable, relative manifest paths inside the simulation directory."""
    if not isinstance(value, str) or not value:
        raise ValueError("Expected a relative 'vcd' path in the manifest")
    parts = value.split("/")
    if parts[0].lower() == "lab.vvp":
        raise ValueError("VCD path conflicts with the compiled simulation")
    for part in parts:
        if (not part or part.endswith((".", " ")) or "\\" in part or ":" in part
                or "\0" in part or _reserved(part)):
            raise ValueError(f"Invalid relative VCD path: {value!r}")
    return Path(value)


def _check_directories(directory: Path) -> None:
    for parent in reversed([directory, *directory.parents]):
        info = parent.lstat()
        # Darwin exposes these two root-owned aliases to applications.
        # Never resolve a user-provided descendant before checking it.
        if (sys.platform == "darwin" and parent in (Path("/tmp"), Path("/var"))
                and stat.S_ISLNK(info.st_mode)
                and parent.readlink() in (Path("private") / parent.name, Path("/private") / parent.name)):
            continue
        if not stat.S_ISDIR(info.st_mode) or _is_reparse_point(info):
            raise ValueError(f"Expected a directory without links: {parent}")


def _is_reparse_point(info: os.stat_result) -> bool:
    # Windows junctions are not necessarily reported as symbolic links.
    return bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def check_destination(destination: Path) -> None:
    if not destination.name or ".." in destination.parts:
        raise ValueError(f"Invalid VCD destination: {destination}")
    if os.name == "nt":
        if destination.anchor and (not destination.is_absolute() or destination.drive.startswith("\\")):
            raise ValueError(f"Expected a local VCD destination: {destination}")
        if any(_reserved(p) or ":" in p for p in destination.parts if p != destination.anchor):
            raise ValueError(f"Invalid VCD destination: {destination}")
    _check_directories(destination.absolute().parent)
    try:
        destination.lstat()
    except FileNotFoundError:
        return
    raise FileExistsError(f"VCD destination already exists: {destination}")


def _check_header(stream) -> None:
    # A sanity check for Icarus dumps, not a full waveform parser.
    has_variable = False
    for line in stream:
        if line.lstrip().startswith(b"$var "):
            has_variable = True
        if line.split() == [b"$enddefinitions", b"$end"]:
            if has_variable and stream.read(1):
                stream.seek(0)
                return
            break
    raise ValueError("Empty or invalid VCD output")


def export_vcd(source: Path, destination: Path) -> None:
    """Validate after vvp exits and publish a complete copy without replacing files."""
    _check_directories(source.parent)
    info = source.lstat()
    if not stat.S_ISREG(info.st_mode) or _is_reparse_point(info) or info.st_nlink != 1:
        raise ValueError(f"Expected a regular VCD file without links: {source}")
    check_destination(destination)
    with source.open("rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise ValueError("VCD file changed during export")
        _check_header(stream)
        # Stage on the destination filesystem. Linking fails if another writer
        # created the target after our check, and never exposes a partial copy.
        staged = tempfile.NamedTemporaryFile(dir=destination.parent, delete=False)
        try:
            with staged:
                shutil.copyfileobj(stream, staged)
            os.link(staged.name, destination)
        finally:
            Path(staged.name).unlink()
