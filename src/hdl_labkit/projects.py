"""Local project boundaries for the optional desktop editor."""
import json
import os
import re
import tempfile
from pathlib import Path

from .desktop import local, regular, simulate
from .templates import scaffold
from .vcd import _check_directories, _reserved, declared_path

LIMIT = 256 * 1024
MANIFEST = "lab.json"


def component(name):
    if (not isinstance(name, str) or not re.fullmatch(r"[\w-][\w .-]{0,79}", name)
            or name.endswith((" ", ".")) or _reserved(name)):
        raise ValueError("Invalid name / 无效名称")
    return name


def source(name):
    if not isinstance(name, str) or not name.endswith((".v", ".sv")):
        raise ValueError("Expected .v or .sv / 请选择 Verilog 文件")
    parts = name.split("/")
    if len(parts) > 12:
        raise ValueError("Too many folders / 目录过深")
    return Path(*(component(p) for p in parts))


def path_for(root, name):
    path = local(root) / (name if name in (MANIFEST, "README.md") else source(name))
    _check_directories(path.parent)
    return path


def check_text(data):
    if len(data) > LIMIT or b"\0" in data:
        raise ValueError("Expected text up to 256 KiB / 文本上限 256 KiB")
    return data.decode("utf-8")


def read(root, name):
    path = path_for(root, name)
    info = regular(path)
    if info.st_nlink != 1 or info.st_size > LIMIT:
        raise ValueError("Linked or large file / 链接或文件过大")
    with path.open("rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise ValueError("File changed / 文件已变动")
        return check_text(stream.read(LIMIT + 1))


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key / JSON 键名重复")
    return result


def _invalid_number(value):
    raise ValueError("Invalid JSON number / 无效数值")


def validate(root, text, *, check_files=True):
    try:
        doc = json.loads(text, object_pairs_hook=_unique, parse_constant=_invalid_number)
    except RecursionError as exc:
        raise ValueError("JSON too deep / JSON 嵌套过深") from exc
    if not isinstance(doc, dict):
        raise ValueError("Expected JSON object / 清单应为 JSON 对象")
    component(doc.get("name", "lab"))
    top = doc.get("top")
    if not isinstance(top, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_$]*", top):
        raise ValueError("Invalid top / 顶层模块名无效")
    timeout = doc.get("timeout", 15)
    if type(timeout) is not int or not 1 <= timeout <= 300:
        raise ValueError("Timeout 1–300 s / 超时须为 1 至 300 秒")
    if "vcd" in doc:
        path = declared_path(doc["vcd"])
        if path.suffix.lower() != ".vcd":
            raise ValueError("Expected .vcd / 波形后缀应为 .vcd")
        for part in path.parts:
            component(part)
    entries = doc.get("sources")
    if not isinstance(entries, list) or not 1 <= len(entries) <= 32:
        raise ValueError("Expected 1–32 sources / 源文件数量须为 1 至 32")
    seen = set()
    for entry in entries:
        source(entry)
        if entry.casefold() in seen:
            raise ValueError("Duplicate source / 源文件重复")
        seen.add(entry.casefold())
        if check_files:
            read(root, entry)
    return doc


def settings(manifest):
    return validate(manifest.parent, read(manifest.parent, MANIFEST), check_files=False)


def run(manifest, timeout, output, *, trusted):
    if not trusted:
        raise PermissionError("Confirm trust / 请先确认信任")
    load(manifest)
    return simulate(manifest, timeout, output, trusted=trusted)


def load(manifest):
    if manifest.name != MANIFEST:
        raise ValueError("Select lab.json / 请选择 lab.json")
    return validate(manifest.parent, read(manifest.parent, MANIFEST))


def create(parent, name, kind, original=None):
    root = local(parent) / component(name)
    _check_directories(root.parent)
    if original is None:
        files = scaffold(name, kind)
    else:
        doc = load(original)
        files = {entry: read(original.parent, entry) for entry in doc["sources"]}
        doc["name"] = name
        files[MANIFEST] = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
        try:
            files["README.md"] = read(original.parent, "README.md")
        except FileNotFoundError:
            files["README.md"] = f"# {name}\n"
    for text in files.values():
        check_text(text.encode("utf-8"))
    root.mkdir()
    # Exclusive creation throughout. Never recursively remove a partial project.
    # Save the manifest last so validation sees every source.
    for entry in sorted(files, key=lambda item: item == MANIFEST):
        text = files[entry]
        folder = root
        if entry not in ("README.md", MANIFEST):
            for part in source(entry).parts[:-1]:
                folder = folder / part
                folder.mkdir(exist_ok=True)
                _check_directories(folder)
        save(root, entry, text, None)
    return root / MANIFEST


def save(root, name, text, previous):
    """None creates exclusively. Updates require the unmodified editor snapshot."""
    path = path_for(root, name)
    data = text.encode("utf-8")
    check_text(data)
    if name == MANIFEST:
        validate(root, text)
    if previous is None:
        with path.open("xb") as stream:
            stream.write(data)
        return
    if read(root, name) != previous:
        raise ValueError("File changed on disk / 磁盘文件已修改，请重新打开")
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(stream.name)
    try:
        with stream:
            stream.write(data)
        if read(root, name) != previous:
            raise ValueError("File changed on disk / 磁盘文件已修改")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def diagnostic(root, entries, report):
    """Map only exact Icarus diagnostics from listed files. Never open a log path."""
    if report and report["status"] == "fail":
        for line in (report["stderr"] + "\n" + report["stdout"]).splitlines():
            match = re.match(r"^(?:FATAL: )?(.+?):([1-9]\d{0,7}):", line)
            if match:
                for name in entries:
                    if Path(match[1]) == root / name:
                        return name, int(match[2])
    return None
