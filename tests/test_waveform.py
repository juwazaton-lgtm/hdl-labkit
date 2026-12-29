"""Public digital subset and measurements from actual self-checking labs."""
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from hdl_labkit import waveform as wf
from hdl_labkit.desktop import Trace


DATA = b"""$timescale 10 ps $end
$scope module top $end
$var wire 1 ! q $end $var reg 1 " q $end
$scope module u $end $var wire 1 ! q $end
$var reg 8 # bus [7:0] $end
$upscope $end $upscope $end $enddefinitions $end
$dumpvars x! 0" bz # $end
#2 1! b1 # #4 Z! b10XZ # #8 0! b11110000 # #1000000000000000000
"""


class Reader(unittest.TestCase):
    def test_hierarchy_and_alias(self):
        a, b, alias, bus = wf.parse(DATA).signals
        self.assertEqual([s.name for s in (a, b, alias, bus)],
                         ["top.q", "top.q (2)", "top.u.q", "top.u.bus[7:0]"])
        self.assertIs(a.times, alias.times)
        self.assertIs(a.values, alias.values)
        self.assertEqual(a.values, ["X", "1", "Z", "0"])
        self.assertEqual(b.at(4), "0")

    def test_sparse_and_settled(self):
        wave = wf.parse(DATA + b' 1! 0! 0!')
        self.assertEqual(wave.end, 10**18)
        self.assertEqual(wave.signals[0].times, [0, 2, 4, 8])

    def test_time_and_cursors(self):
        wave = wf.parse(DATA)
        self.assertEqual(wave.delta(8, 2, "ns"), Decimal("0.06"))
        self.assertEqual(wave.delta(2, 8, "fs"), 60000)
        self.assertEqual(wave.time(10**18, "s"), 10**7)
        for unit in wf.UNITS:
            wave = wf.parse(DATA.replace(b"10 ps", b"100" + unit.encode()))
            self.assertEqual(wave.time(2, unit), 200)

    def test_bus(self):
        bus = wf.parse(DATA).signals[-1]
        self.assertEqual(bus.at(1), "ZZZZZZZZ")
        self.assertEqual(wf.display(bus.at(2), 2), "00000001")
        self.assertEqual(wf.display(bus.at(2), 16), "01")
        self.assertEqual(wf.display(bus.at(4), 16), "000010XZ")
        self.assertEqual(wf.display(bus.at(8), 10), "240")
        self.assertEqual(wf.display(bus.at(8), 16), "F0")

    def test_reject(self):
        for data in (b"", b"\x00", DATA[:50], DATA + b" #2", DATA + b" 0?",
                     DATA + b" $dumpvars", DATA + b" b111111111 #",
                     DATA + b" b12 #", DATA + b" r1.0 !", DATA + b" $comment",
                     DATA.replace(b"reg 8", b"real 8"), DATA.replace(b"10 ps", b"2ps"),
                     DATA.replace(b"wire 1 !", b"wire 8 !", 1)):
            with self.subTest(tail=data[-10:]), self.assertRaises(ValueError):
                wf.parse(data)

    def test_limits_and_cancel(self):
        for key in ("MAX_BYTES", "MAX_SIGNALS", "MAX_EVENTS", "MAX_BITS"):
            with patch.object(wf, key, 2), self.assertRaises(ValueError):
                wf.parse(DATA)
        stop = threading.Event()
        stop.set()
        with self.assertRaises(InterruptedError):
            wf.parse(DATA, stop)

    def test_changed_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / "sample.vcd"
            with self.assertRaises(OSError):
                wf.read_vcd(path)
            path.write_bytes(DATA)
            trace = Trace.exported(path)
            path.write_bytes(DATA + b" 1!")
            with self.assertRaises(ValueError):
                wf.read_vcd(trace)
            with path.open("wb") as stream:
                stream.truncate(wf.MAX_BYTES + 1)
            with self.assertRaises(ValueError):
                wf.read_vcd(path)


@unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "Icarus unavailable")
class Measurements(unittest.TestCase):
    def lab(self, name):
        manifest = Path(__file__).resolve().parents[1] / "examples" / name / "lab.json"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / "test.vcd"
            report = json.loads(subprocess.check_output(
                [sys.executable, "-m", "hdl_labkit", "run", manifest, "--json", "--vcd", path],
                timeout=45))
            self.assertEqual(report["status"], "pass")
            self.assertIn("LABKIT_PASS", report["stdout"].splitlines())
            wave = wf.read_vcd(path)
        self.assertEqual(wave.time(1000, "ns"), 1)
        return {s.name.split("[")[0]: s for s in wave.signals}

    def test_adders(self):
        for name, output, size in [("half_adder", "tb.carry", 4), ("full_adder", "tb.cout", 8)]:
            signals = self.lab(name)
            for i in range(size):
                tick = i * 1000
                result = signals[output].at(tick) + signals["tb.sum"].at(tick)
                self.assertEqual(int(result, 2), i.bit_count())

    def test_mux(self):
        s = self.lab("mux4")
        for i in range(64):
            self.assertEqual(s["tb.y"].at(i*1000), s["tb.data"].at(i*1000)[3-i%4])

    def test_shift(self):
        q = self.lab("shift_register")["tb.q"]
        self.assertEqual([int(q.at(t*1000), 2) for t in range(5, 80, 10)],
                         [0, 1, 2, 2, 5, 11, 6, 0])

    def test_counter(self):
        s = self.lab("counter")
        self.assertEqual(s["tb.reset"].at(60000), "1")
        self.assertEqual([s["tb.count"].at(t) for t in (35000, 45000, 60000, 64999, 65000)],
                         ["11", "00", "01", "01", "00"])

    def test_fsm(self):
        signal = self.lab("fsm")["tb.detected"]
        self.assertEqual([(t, v) for t, v in zip(signal.times, signal.values) if t >= 35000],
                         [(35000, "1"), (45000, "0"), (55000, "1"), (65000, "0"),
                          (165000, "1"), (175000, "0")])

    def test_dividers(self):
        s = self.lab("clock_divider")
        for divisor in (2, 5, 6, 8):
            signal = s[f"tb.div{divisor}"]
            i = signal.values.index("1")
            rise, fall, repeat = signal.times[i:i+3]
            self.assertEqual(repeat - rise, divisor * 10000)
            self.assertEqual(fall - rise, ((divisor+1)//2) * 10000)

    def test_pwm(self):
        pulse = self.lab("pwm")["tb.pulse"]
        for code in range(16):
            frame = [pulse.at((445 + 80*code + 10*i)*1000) for i in range(8)]
            self.assertEqual("".join(frame), ("1"*code + "0"*8)[:8])
        self.assertEqual(pulse.times[pulse.values.index("1"):][:2], [95000, 135000])
