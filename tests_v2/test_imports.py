import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from prefscript.codegen import ScriptMaker
from prefscript.gnums import GNumCalc
from prefscript.script import PReFScript


class ImportTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve()
        self.root = self.folder / 'root.prfs'
        self.root.write_text('import "child"\nmain: id\n')
        self.child = self.folder / 'child.prfs'
        self.child.write_text('helper: id\n')

    def test_independent_roots_import_the_same_file(self):
        for generator in (ScriptMaker, GNumCalc):
            with self.subTest(generator=generator):
                first = generator(PReFScript(), self.root)
                second = generator(PReFScript(), self.root)
                for visitor in (first, second):
                    visitor.importing('"child"')
                    self.assertIn('helper', visitor.script)

    def test_cycle_and_repeated_import_are_skipped(self):
        self.child.write_text('import "root"\nhelper: id\n')
        for generator in (ScriptMaker, GNumCalc):
            with self.subTest(generator=generator):
                visitor = generator(PReFScript(), self.root)
                visitor.importing('"child"')
                helper = visitor.script['helper']
                visitor.importing('"child.prfs"')
                self.assertIs(visitor.script['helper'], helper)
