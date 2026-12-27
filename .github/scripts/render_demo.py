"""Regenerate README SVGs from the installed CLI and the bundled FSM."""
import json
import subprocess
import tempfile
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "media"


def frame(height, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" role="img">',
            f'<title>{escape(title)}</title>',
            '<rect width="100%" height="100%" rx="16" fill="#101b30"/>',
            '<g font-family="Consolas, monospace" font-size="20" fill="#e8f0ff">']


def save(name, elements):
    (OUT / name).write_bytes(("\n".join(elements + ["</g>", "</svg>"]) + "\n").encode())


def run_labs(folder):
    term = frame(304, "HDL LabKit • Icarus Verilog")
    for i, lab in enumerate(("half_adder", "counter", "fsm")):
        args = ["hdl-labkit", "run", f"examples/{lab}/lab.json", "--json"]
        if lab == "fsm":
            args += ["--vcd", "detector.vcd"]
        command = " ".join(args)
        args[2] = str(ROOT / args[2])
        result = subprocess.run(args, cwd=folder, capture_output=True, check=True)
        report = json.loads(result.stdout)
        if report["status"] != "pass" or report["exit_code"] != 0:
            raise ValueError(lab)
        marker = next(line for line in report["stdout"].splitlines() if line == "LABKIT_PASS")
        fields = {key: report[key] for key in ("status", "exit_code", "phase", "vcd") if key in report}
        y = 42 + i * 94
        term += [f'<text x="26" y="{y}">$ {escape(command)}</text>',
                 f'<text x="26" y="{y+34}" font-size="17" fill="#64efd4">{marker}   {escape(json.dumps(fields))}</text>']
        print(command, marker, fields)
    save("terminal.svg", term)


def render_trace(path):
    # This fixture uses scalar signals and a 1 ps timescale.
    lines = path.read_text().splitlines()
    if "1ps" not in "".join("".join(lines).split()):
        raise ValueError("Unexpected timescale")
    names = ["clk", "reset", "bit_in", "detected"]
    ids, traces = {}, {name: [] for name in names}
    time = 0
    for line in lines:
        if line.startswith("$var"):
            _, _, width, key, name, *_ = line.split()
            if width == "1" and name in traces:
                ids[key] = name
        elif line.startswith("#"):
            time = int(line[1:])
        elif line and line[0] in "01xz" and line[1:] in ids:
            traces[ids[line[1:]]].append((time, line[0]))
    if time != 180000 or any(not t or t[0][0] for t in traces.values()):
        raise ValueError("Incomplete FSM trace")
    svg = frame(326, "101 detector • 0–180 ns")
    for ns in range(0, 181, 10):
        x = 139 + ns * 4.35
        svg.append(f'<path d="M{x:g} 56V301" stroke="#34445b"/>')
        if ns % 20 == 0:
            svg.append(f'<text x="{x:g}" y="38" text-anchor="middle" font-size="16">{ns}</text>')
    svg.append('<text x="24" y="38" fill="#93b1d8">ns</text>')
    for row, (name, events) in enumerate(traces.items()):
        y = 92 + row * 60
        svg.append(f'<text x="24" y="{y+6}">{name}</text>')
        points = []
        for (start, bit), (end, _) in zip(events, events[1:] + [(time, None)]):
            x, right = 139 + start * .00435, 139 + end * .00435
            level = y + {"1": -14, "0": 14, "x": 0, "z": 0}[bit]
            if bit in "xz":
                svg.append(f'<text x="{x:g}" y="{y-4}" fill="#ffc064">{bit}</text>')
            points.extend([f"{x:g},{level}", f"{right:g},{level}"])
        color = "#ffcf70" if name == "detected" else "#64efd4"
        svg.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
    print("detected (ps)", traces["detected"])
    save("fsm.svg", svg)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        run_labs(tmp)
        render_trace(Path(tmp) / "detector.vcd")
