"""Draw the published timing diagrams from the seven Icarus testbenches.

Run from a trusted checkout with an installed hdl-labkit and Icarus on PATH.
This small reader handles the scalar and binary signals in these fixtures only.
"""
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Each view starts at 0 ns. Keep the complete simulation in the exported VCD.
VIEWS = {
    "half_adder": (4, 1, ("a", "b", "sum", "carry")),
    "counter": (80, 10, ("clk", "reset", "count")),
    "full_adder": (8, 1, ("a", "b", "cin", "sum", "cout")),
    "mux4": (16, 2, ("data", "sel", "y")),
    "shift_register": (80, 10, ("clk", "reset", "enable", "serial_in", "q")),
    "clock_divider": (240, 20, ("clk", "reset", "div2", "div5", "div6", "div8")),
    "pwm": (410, 40, ("clk", "reset", "duty", "pulse")),
}


def read_trace(path, names):
    content = path.read_text(encoding="ascii")
    if not re.search(r"\$timescale\s+1\s*ps\s+\$end", content):
        raise ValueError("Expected the bundled 1 ps timescale")
    scope, signals, widths = [], {}, {}
    events = {name: {} for name in names}
    now = 0
    for line in content.splitlines():
        if line.startswith("$scope "):
            scope.append(line.split()[2])
        elif line.startswith("$upscope"):
            scope.pop()
        elif line.startswith("$var ") and scope == ["tb"]:
            _, _, width, key, name, *_ = line.split()
            if name in events:
                signals[key] = name
                widths[name] = int(width)
        elif line.startswith("#"):
            now = int(line[1:])
        elif line and line[0] in "01xzZbBX":
            if line[0] in "bB":
                value, key = line[1:].split()
            else:
                value, key = line[0], line[1:]
            if key in signals:
                events[signals[key]][now] = value.lower()
    if any(0 not in samples for samples in events.values()):
        raise ValueError("Missing initial signal values")
    return now, widths, events


def render(lab, path):
    end, step, names = VIEWS[lab]
    duration, widths, events = read_trace(path, names)
    if duration < end * 1000:
        raise ValueError("Truncated simulation")

    def x(ps):
        return round(140 + ps * 900 / (end * 1000), 2)

    height = 66 + 54 * len(names)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1070 {height}">',
        f'<title>{lab} | Icarus Verilog | 0–{end} ns</title>',
        '<rect width="100%" height="100%" rx="12" fill="#112238"/>',
        '<g font-family="Consolas,monospace" font-size="17" fill="#e5efff">',
        '<text x="24" y="32">ns</text>',
    ]
    for ns in range(0, end + 1, step):
        grid = x(ns * 1000)
        svg += [f'<path d="M{grid} 44V{height-20}" stroke="#344d68"/>',
                f'<text x="{grid}" y="32" text-anchor="middle">{ns}</text>']
    for row, name in enumerate(names):
        y = 75 + 54 * row
        color = "#ffce76" if name in ("sum", "carry", "cout", "count", "q", "y", "pulse") or name.startswith("div") else "#6de2d0"
        svg.append(f'<text x="24" y="{y+6}">{name}</text>')
        samples = [(t, v) for t, v in events[name].items() if t < end * 1000]
        points = []
        for index, (time, value) in enumerate(samples):
            stop = samples[index+1][0] if index+1 < len(samples) else end * 1000
            a, b = x(time), x(stop)
            if widths[name] == 1:
                level = y + {"0": 14, "1": -14, "x": 0, "z": 0}[value]
                points.extend((f"{a},{level}", f"{b},{level}"))
                if value in ("x", "z"):
                    svg.append(f'<text x="{a}" y="{y-4}" font-size="13">{value}</text>')
            else:
                if value.isdigit():
                    value = str(int(value, 2)) if name == "duty" else value.zfill(widths[name])
                svg += [
                    f'<path d="M{a} {y}l5 -15H{b-5:g}l5 15 -5 15H{a+5:g}Z" stroke="{color}" fill="none"/>',
                    f'<text x="{(a+b)/2:g}" y="{y+6}" text-anchor="middle">{value}</text>',
                ]
        if points:
            svg.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2"/>')
    return "\n".join(svg + ["</g>", "</svg>"]) + "\n"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        for lab in VIEWS:
            folder = ROOT / "examples" / lab
            trace = Path(tmp).resolve() / f"{lab}.vcd"
            run = subprocess.run(
                ["hdl-labkit", "run", folder / "lab.json", "--json", "--vcd", trace],
                capture_output=True, check=True, timeout=45,
            )
            if json.loads(run.stdout)["status"] != "pass":
                raise RuntimeError(lab)
            (folder / "waveform.svg").write_bytes(render(lab, trace).encode())
            print(f"{lab} verified and rendered")
