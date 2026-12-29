import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class ImportFolders(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.first = self.root / "first"
        self.second = self.root / "second folder"
        self.first.mkdir()
        self.second.mkdir()
        (self.first / "outer.prfs").write_text('import "inner"\nouter: inner\n')
        (self.second / "inner.prfs").write_text("inner: id\n")

    def check_import(self, *args, pragmas=""):
        source = self.root / "example.prfs"
        source.write_text(pragmas + 'import "outer"\nmain: outer\n')
        result = subprocess.run(
            [sys.executable, "-m", "prefscript.prefscript", *args, source, "7"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "7")

    def test_repeated_flags(self):
        self.check_import("-I", self.first, "--import_folder", self.second)

    def test_repeated_pragmas(self):
        self.check_import(pragmas=f"#pragma import_folder: {self.first}\n"
                                   f"#pragma import_folder: {self.second}\n")

    def test_flags_before_pragmas(self):
        (self.second / "outer.prfs").write_text("outer: undefined\n")
        self.check_import("-I", self.first,
                          pragmas=f"#pragma import_folder: {self.second}\n")

    def test_goedel_imports_inherit_folders(self):
        from prefscript.gnums import GNumCalc
        from prefscript.script import PReFScript

        calc = GNumCalc(PReFScript(), self.root / "example.prfs",
                        [self.first, self.second])
        calc.importing("outer")
        self.assertIn("inner", calc.script)
        self.assertIn("outer", calc.script)

    def test_local_fallback(self):
        (self.root / "outer.prfs").write_text("outer: id\n")
        self.check_import()
