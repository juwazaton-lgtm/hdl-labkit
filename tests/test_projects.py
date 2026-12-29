"""Project editor checks, including real Icarus diagnostics."""
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hdl_labkit import projects as p
from hdl_labkit.waveform import read_vcd


class Projects(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.parent = Path(tmp.name).resolve()
        self.manifest = p.create(self.parent, "first lab", "comb")
        self.root = self.manifest.parent
        self.doc = p.load(self.manifest)

    def test_template_files(self):
        for name in ("seq", "blank", "comb"):
            path = p.create(self.parent, name, name)
            doc = p.load(path)
            self.assertEqual(doc["top"], "tb")
            self.assertTrue((path.parent / "README.md").is_file())
            self.assertIn("tb.v", doc["sources"])
            self.assertIn("labkit_vcd", p.read(path.parent, "tb.v"))

    def test_invalid_config(self):
        for key, values in {
            "timeout": [True, 0, 301, 2.5, "10"],
            "top": ["bad name", "-o", None],
            "name": ["../test", ".", "x:"],
            "sources": [[], ["tb.v"]*2, ["../tb.v"], ["lab.json"], ["a//tb.v"],
                        ["C:/tb.v"], ["~/tb.v"], [r"..\tb.v"], ["/tb.v"], [None]],
            "vcd": ["../t.vcd", "/t.vcd", "tb.v", "t/../x.vcd"],
        }.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    p.validate(self.root, json.dumps(dict(self.doc, **{key: value})))
        for text in ["null", "{", '{"top":"tb","top":"demo"}', "["*5000]:
            with self.assertRaises(ValueError):
                p.validate(self.root, text)

    def test_configuration_and_nested_import(self):
        (self.root / "rtl").mkdir()
        p.save(self.root, "rtl/extra.sv", "module extra; endmodule", None)
        self.doc["sources"].append("rtl/extra.sv")
        self.doc.update(timeout=60, extra="keep")
        p.save(self.root, "lab.json", json.dumps(self.doc), p.read(self.root, "lab.json"))
        (self.root / "private.txt").write_text("ignore")
        with patch("subprocess.run") as run:
            path = p.create(self.parent, "duplicate", "comb", self.manifest)
            self.assertEqual(p.load(path), dict(self.doc, name="duplicate"))
            self.assertFalse((path.parent / "private.txt").exists())
            run.assert_not_called()

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            p.create(self.parent, "first lab", "blank")
        with self.assertRaises(FileExistsError):
            p.save(self.root, "tb.v", "oops", None)
        before = p.read(self.root, "tb.v")
        p.save(self.root, "tb.v", "// saved", before)
        with self.assertRaises(ValueError):
            p.save(self.root, "tb.v", "stale", before)
        self.assertEqual(p.read(self.root, "tb.v"), "// saved")

    def test_bad_text(self):
        for text in ["\0", "a"*(p.LIMIT+1)]:
            with self.assertRaises(ValueError):
                p.save(self.root, "extra.v", text, None)
        (self.root / "extra.v").write_bytes(b"\xff")
        with self.assertRaises(ValueError):
            p.read(self.root, "extra.v")

    def test_reject_linked_source(self):
        outside = self.parent / "outside.v"
        outside.write_text("outside")
        target = self.root / "tb.v"
        target.unlink()
        os.link(outside, target)
        with self.assertRaises(ValueError):
            p.load(self.manifest)
        with self.assertRaises(ValueError):
            p.save(self.root, "tb.v", "changed", "outside")
        self.assertEqual(outside.read_text(), "outside")

    def test_reject_linked_directory(self):
        if os.name == "nt":
            import _winapi
            _winapi.CreateJunction(str(self.parent), str(self.root / "linked"))
        else:
            (self.root / "linked").symlink_to(self.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            p.save(self.root, "linked/escape.v", "", None)
        self.assertFalse((self.parent / "escape.v").exists())

    def test_trust_and_unrecognized_log(self):
        with patch("hdl_labkit.projects.simulate") as run:
            with self.assertRaises(PermissionError):
                p.run(self.manifest, 15, None, trusted=False)
            run.assert_not_called()
        report = dict(status="fail", stderr="other.v:4: syntax error", stdout="")
        self.assertIsNone(p.diagnostic(self.root, self.doc["sources"], report))

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "Icarus unavailable")
    def test_simulation_and_repair(self):
        def simulate(output=None):
            return p.run(self.manifest, 15, output, trusted=True)

        self.assertEqual(simulate()["status"], "pass")
        name = "compare4.v"
        good = p.read(self.root, name)
        wrong = good.replace("a > b", "a >= b")
        p.save(self.root, name, wrong, good)
        report = simulate()
        self.assertEqual(report["status"], "fail")
        self.assertEqual(p.diagnostic(self.root, self.doc["sources"], report), ("tb.v", 22))
        broken = good.replace("a > b", "a >")
        p.save(self.root, name, broken, wrong)
        report = simulate()
        self.assertEqual(report["phase"], "compile")
        self.assertEqual(p.diagnostic(self.root, self.doc["sources"], report), (name, 3))
        p.save(self.root, name, good, broken)
        output = self.parent / "proof.vcd"
        report = simulate(output)
        self.assertEqual((report["schema_version"], report["exit_code"]), (1, 0))
        wave = read_vcd(output)
        self.assertEqual(wave.time(wave.end, "ns"), 256)
        for kind, expected in [("seq", "pass"), ("blank", "fail")]:
            lab = p.create(self.parent, kind, kind)
            self.assertEqual(p.run(lab, 15, None, trusted=True)["status"], expected)
