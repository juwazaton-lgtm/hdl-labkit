import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hdl_labkit.vcd import check_destination, declared_path, export_vcd

DUMP = b"$var wire 1 ! clk $end\n$enddefinitions $end\n#0\n0!\n"


class ExportSafetyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source.vcd"
        self.source.write_bytes(DUMP)
        self.target = self.root / "export.vcd"

    def test_invalid_declarations(self):
        for path in (None, 12, "", ".", "..", "/abs", "../x", "a/../x", "a//x",
                     "C:/x", "C:x", r"..\x", r"\\host\share\x", "x:stream",
                     "lab.vvp", "NUL", "a\0b"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                declared_path(path)

    def test_invalid_destinations(self):
        for dest in (self.root, self.root / ".." / "x", self.root / "missing" / "x"):
            with self.subTest(dest=dest), self.assertRaises((ValueError, OSError)):
                check_destination(dest)

    def test_invalid_artifact(self):
        for content in (b"", b"not a waveform", b"$enddefinitions $end\n"):
            self.source.write_bytes(content)
            with self.subTest(content=content), self.assertRaises(ValueError):
                export_vcd(self.source, self.target)
            self.assertFalse(self.target.exists())
        with self.assertRaises(ValueError):
            export_vcd(self.root, self.target)

    def test_system_temp_directories(self):
        bases = [Path(tempfile.gettempdir())]
        if sys.platform == "darwin":
            bases.extend([Path("/tmp"), Path("/var/tmp")])
        for base in bases:
            with self.subTest(base=base), tempfile.TemporaryDirectory(dir=base) as tmp:
                target = Path(tmp) / "trace.vcd"
                export_vcd(self.source, target)
                self.assertEqual(target.read_bytes(), DUMP)

    def test_hard_link(self):
        alias = self.root / "alias"
        os.link(self.source, alias)
        with self.assertRaises(ValueError):
            export_vcd(alias, self.target)
        self.assertFalse(self.target.exists())

    def test_symlink_escapes(self):
        alias = self.root / "alias"
        try:
            alias.symlink_to(self.source)
        except OSError as error:
            if getattr(error, "winerror", None) == 1314:
                self.skipTest("Creating symlinks requires Windows privileges")
            raise
        with self.assertRaises(ValueError):
            export_vcd(alias, self.target)
        link = self.root / "linked"
        link.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            export_vcd(link / self.source.name, self.target)
        with self.assertRaises(ValueError):
            check_destination(link / self.target.name)
        dangling = self.root / "dangling"
        dangling.symlink_to(self.target)
        with self.assertRaises(FileExistsError):
            check_destination(dangling)
        self.assertFalse(self.target.exists())

    def test_copy_failure_cleans_staging_file(self):
        with patch("hdl_labkit.vcd.shutil.copyfileobj", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                export_vcd(self.source, self.target)
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_destination_created_during_copy(self):
        def race(source, staged):
            self.target.write_bytes(b"another writer")
            staged.write(source.read())

        with patch("hdl_labkit.vcd.shutil.copyfileobj", side_effect=race):
            with self.assertRaises(FileExistsError):
                export_vcd(self.source, self.target)
        self.assertEqual(self.target.read_bytes(), b"another writer")
        self.assertCountEqual(self.root.iterdir(), [self.source, self.target])
