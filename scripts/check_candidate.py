"""Audit the two distribution files and record or verify their digests."""
import argparse
import hashlib
import tarfile
from configparser import ConfigParser
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile

from check_wheel import LABS, NEW_LABS, ROOT, check_metadata, require

DIST = ROOT / "dist"
VERSION = "0.3.0"
NAME = f"hdl_labkit-{VERSION}"
WHEEL = DIST / f"{NAME}-py3-none-any.whl"
SDIST = DIST / f"{NAME}.tar.gz"
MODULES = {"__init__.py", "__main__.py", "cli.py", "vcd.py", "desktop.py", "gui.py", "waveform.py", "viewer.py",
           "projects.py", "editor.py", "templates.py"}
SCREENSHOTS = {"docs/gui/light.png", "docs/gui/dark.png", "docs/gui/waves.png", "docs/gui/editor.png"}
DEMO = "docs/media/fsm-demo.gif"
SOURCES = {
    "docs/CUSTOM.md", "tests/test_projects.py",
    DEMO, "examples/half_adder/README.md", "examples/half_adder/waveform.svg",
    "examples/counter/waveform.svg",
    "docs/GUI.md", "docs/GUI.zh-CN.md", "scripts/check_gui.py", "tests/test_gui.py",
    *SCREENSHOTS, "docs/TRIAL.md", "docs/RELEASE-0.2.0.md", "docs/RELEASE-0.3.0.md",
    "pyproject.toml", "README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md",
    "MANIFEST.in", "scripts/check_wheel.py", "scripts/check_candidate.py",
    "docs/TEACHING.md", "docs/media/fsm.svg", "docs/media/terminal.svg",
    "docs/GUIDE.md", "docs/FEEDBACK.md", "docs/README.zh-CN.md", "docs/RELEASE.md", "docs/ROADMAP.md",
    "tests/test_cli.py", "tests/test_runner.py", "tests/test_waveform.py", "tests/test_vcd.py",
    "examples/half_adder/half_adder.v", "examples/counter/counter.v",
    "examples/fsm/sequence_detector.v", "examples/counter/README.md", "examples/fsm/README.md",
}
SOURCES.update(f"src/hdl_labkit/{module}" for module in MODULES)
SOURCES.update({"examples/README.md", "scripts/render_waveforms.py", "tests/test_teaching.py"})
for lab in NEW_LABS:
    SOURCES.update(f"examples/{lab}/{name}" for name in (f"{lab}.v", "README.md", "waveform.svg"))
for lab in LABS:
    SOURCES.update({f"examples/{lab}/tb.v", f"examples/{lab}/lab.json", f"examples/{lab}/circuit.svg"})


def check_files(files, expected, generated):
    require(files.keys() == expected.keys() | generated,
            f"Unexpected or missing package files: {files.keys() ^ (expected.keys() | generated)}")
    for path, data in files.items():
        if path == DEMO:
            require(data.startswith(b"GIF89a") and data == (ROOT / DEMO).read_bytes(),
                    "Unexpected demo GIF")
            continue
        if path in SCREENSHOTS:
            require(data.startswith(b"\x89PNG\r\n\x1a\n") and data == (ROOT / path).read_bytes(),
                    f"Unexpected GUI screenshot: {path}")
            continue
        text = data.decode("utf-8").replace("\r\n", "\n")
        require("\0" not in text, f"Binary content in {path}")
        if path in expected:
            require(text == (ROOT / expected[path]).read_text(encoding="utf-8"),
                    f"Source mismatch: {path}")


def audit():
    require(check_metadata(WHEEL) == VERSION, "Wrong candidate version")
    for path in ("README.md", "docs/README.zh-CN.md", "CHANGELOG.md",
                 "docs/TRIAL.md", f"docs/RELEASE-{VERSION}.md"):
        require(f"v{VERSION}" in (ROOT / path).read_text(encoding="utf-8"),
                f"Missing candidate version in {path}")

    with ZipFile(WHEEL) as archive:
        info = f"{NAME}.dist-info/"
        expected = {f"hdl_labkit/{m}": f"src/hdl_labkit/{m}" for m in MODULES}
        expected[info + "licenses/LICENSE"] = "LICENSE"
        generated = {info + n for n in ("METADATA", "RECORD", "WHEEL", "entry_points.txt", "top_level.txt")}
        files = {item.filename: archive.read(item) for item in archive.infolist()}
        require(len(files) == len(archive.infolist()), "Duplicate wheel member")
        check_files(files, expected, generated)
        points = ConfigParser(interpolation=None)
        points.read_string(files[info + "entry_points.txt"].decode("utf-8"))
        require(dict(points["console_scripts"]) == {
            "hdl-labkit": "hdl_labkit.cli:main",
            "hdl-labkit-gui": "hdl_labkit.gui:main",
        }, "Unexpected CLI or GUI entry point")

    with tarfile.open(SDIST) as archive:
        files = {}
        for item in archive:
            if item.isdir():
                continue
            require(item.isfile() and item.name.startswith(NAME + "/"), f"Unsafe member: {item.name}")
            path = item.name[len(NAME) + 1:]
            require(path not in files, f"Duplicate member: {path}")
            files[path] = archive.extractfile(item).read()
        generated = {"setup.cfg", "PKG-INFO"}
        generated.update("src/hdl_labkit.egg-info/" + n for n in
                         ("PKG-INFO", "SOURCES.txt", "dependency_links.txt", "entry_points.txt", "top_level.txt"))
        check_files(files, {p: p for p in SOURCES}, generated)
        for entry in ("PKG-INFO", "src/hdl_labkit.egg-info/PKG-INFO"):
            metadata = BytesParser().parsebytes(files[entry])
            require(metadata["Name"] == "hdl-labkit" and metadata["Version"] == VERSION
                    and metadata["License-Expression"] == "MIT", f"Unexpected metadata in {entry}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Check an existing SHA256SUMS.txt")
    parser.add_argument("--expected", nargs=2, metavar=("WHEEL_SHA256", "SDIST_SHA256"))
    args = parser.parse_args()
    audit()
    digests = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in (WHEEL, SDIST)}
    if args.expected:
        require(list(digests.values()) == args.expected, "Digests differ from the build job")
    sums = "".join(f"{digest}  {p.name}\n" for p, digest in digests.items())
    path = DIST / "SHA256SUMS.txt"
    if args.verify:
        require(path.read_text(encoding="ascii") == sums, "Candidate checksum mismatch")
    else:
        path.write_text(sums, encoding="ascii", newline="\n")
    print(sums, end="")
