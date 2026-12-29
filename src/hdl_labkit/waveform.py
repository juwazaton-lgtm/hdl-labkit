"""Bounded digital subset of ASCII VCD. All event times are integer ticks."""
import os
import re
from bisect import bisect_right
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from .desktop import Trace

MAX_BYTES = 8 * 1024 * 1024
MAX_SIGNALS = 1024
MAX_EVENTS = 200_000
MAX_BITS = 8_000_000
UNITS = {"s": 15, "ms": 12, "us": 9, "ns": 6, "ps": 3, "fs": 0}
KINDS = "wire reg integer parameter time tri tri0 tri1 wand wor supply0 supply1 logic bit".split()


@dataclass
class Signal:
    name: str
    width: int
    times: list[int] = field(default_factory=list)
    values: list[str] = field(default_factory=list)

    def at(self, tick):
        index = bisect_right(self.times, tick)
        return self.values[index - 1] if index else "X" * self.width


@dataclass
class Waveform:
    step: int
    unit: str
    signals: list[Signal]
    end: int

    def time(self, ticks, unit):
        return Decimal(ticks * self.step).scaleb(UNITS[self.unit] - UNITS[unit])

    def delta(self, a, b, unit):
        return self.time(abs(b - a), unit)


def display(bits, radix):
    if radix == 2 or len(bits) == 1 or "X" in bits or "Z" in bits:
        return bits
    number = int(bits, 2)
    return str(number) if radix == 10 else format(number, f"0{(len(bits)+3)//4}X")


def read_vcd(source: Path | Trace, cancel=None):
    trace = source if isinstance(source, Trace) else Trace.exported(source)
    if trace.identity[2] > MAX_BYTES:
        raise ValueError("VCD exceeds 8 MiB")
    if Trace.exported(trace.path) != trace:
        raise ValueError("Changed VCD")
    with trace.path.open("rb") as stream:
        info = os.fstat(stream.fileno())
        if (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns) != trace.identity:
            raise ValueError("Changed VCD")
        data = stream.read(MAX_BYTES + 1)
    if len(data) != trace.identity[2] or Trace.exported(trace.path) != trace:
        raise ValueError("Changed VCD")
    return parse(data, cancel)


def _tokens(data, cancel):
    if not data or len(data) > MAX_BYTES or re.search(rb"[^\t\n\r -~]", data):
        raise ValueError("Expected ASCII VCD up to 8 MiB")
    for i, match in enumerate(re.finditer(rb"\S+", data)):
        if i % 512 == 0 and cancel and cancel.is_set():
            raise InterruptedError
        if match.end() - match.start() > 1024:
            raise ValueError("Token too long")
        yield match.group().decode("ascii")


def parse(data: bytes, cancel=None):
    tokens = _tokens(data, cancel)
    scope, signals, ids, names = [], [], {}, set()
    scale = None
    header = True
    dumping = False
    now = events = bits = 0

    def take():
        word = next(tokens, None)
        if word is None:
            raise ValueError("Unexpected EOF")
        return word

    def end():
        if take() != "$end":
            raise ValueError("Expected $end")

    for word in tokens:
        if word == "$comment" or (header and word in ("$version", "$date")):
            while take() != "$end":
                pass
        elif header:
            if word == "$timescale" and scale is None:
                spec = take()
                if spec.isdigit():
                    spec += take()
                scale = re.fullmatch(r"(1|10|100)([munpf]?s)", spec)
                if not scale:
                    raise ValueError("Unsupported timescale")
            elif word == "$scope":
                if len(scope) >= 32 or take() not in ("module", "task", "function", "begin", "fork"):
                    raise ValueError("Invalid scope")
                name = take()
                if name == "$end":
                    raise ValueError("Missing scope name")
                scope.append(name)
            elif word == "$upscope" and scope:
                scope.pop()
            elif word == "$var":
                kind, size, key, ref = take(), take(), take(), take()
                if "$end" in (ref, key) or kind not in KINDS or not re.fullmatch(r"[1-9]\d{0,2}", size):
                    raise ValueError("Unsupported variable")
                width = int(size)
                if width > 256 or len(signals) >= MAX_SIGNALS:
                    raise ValueError("Signal limit")
                suffix = take()
                if suffix != "$end":
                    bounds = re.fullmatch(r"\[(-?\d{1,10})(?::(-?\d{1,10}))?\]", suffix)
                    if not bounds or (bounds[2] and abs(int(bounds[1])-int(bounds[2]))+1 != width):
                        raise ValueError("Invalid range")
                    ref += suffix
                    end()
                name = base = ".".join([*scope, ref])
                if len(name) > 240:
                    raise ValueError("Name too long")
                n = 1
                while name in names:
                    n += 1
                    name = f"{base} ({n})"
                names.add(name)
                signal = Signal(name, width)
                other = ids.setdefault(key, signal)
                if other.width != width:
                    raise ValueError("Alias width mismatch")
                signal.times, signal.values = other.times, other.values
                signals.append(signal)
                continue
            elif word == "$enddefinitions" and not scope and scale and signals:
                header = False
            else:
                raise ValueError("Invalid or unsupported declaration")
            end()
        elif word.startswith("#") and not dumping:
            if not re.fullmatch(r"#\d{1,19}", word) or int(word[1:]) < now:
                raise ValueError("Invalid timestamp")
            now = int(word[1:])
        elif word in ("$dumpvars", "$dumpall", "$dumpon", "$dumpoff") and not dumping:
            dumping = True
        elif word == "$end" and dumping:
            dumping = False
        else:
            vector = word[0] in "bB"
            value, key = (word[1:], take()) if vector else (word[0], word[1:])
            signal = ids.get(key)
            if (not signal or not re.fullmatch("[01xXzZ]+", value)
                    or len(value) > signal.width or (not vector and signal.width != 1)):
                raise ValueError("Invalid or unsupported change")
            events += 1
            bits += signal.width
            if events > MAX_EVENTS or bits > MAX_BITS:
                raise ValueError("Change limit")
            value = value.upper()
            value = value.rjust(signal.width, value[0] if value[0] in "XZ" else "0")
            # Display the settled value at each tick, including delta cycles.
            if signal.times and signal.times[-1] == now:
                signal.times.pop()
                signal.values.pop()
            if not signal.values or signal.values[-1] != value:
                signal.times.append(now)
                signal.values.append(value)
    if header or dumping or not events:
        raise ValueError("Incomplete VCD")
    return Waveform(int(scale[1]), scale[2], signals, now)
