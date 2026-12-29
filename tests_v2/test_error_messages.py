"""CLI regression tests for malformed PReFScript 2.x definitions.

After installing the project, run from the repository root with:
    python -m unittest discover -s tests_v2 -p "test_*.py"
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ErrorMessageTests(unittest.TestCase):
    def run_script(self, source):
        # A separate process matches real CLI use and keeps the global
        # import/definition state from leaking between test cases.
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "case.prfs"
            script.write_text(source, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-m", "prefscript.prefscript", str(script), "7"],
                cwd=directory,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )

    def assert_script_error(self, source, *diagnostics):
        result = self.run_script(source)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        # Check the meaningful diagnostic, not Python's entire traceback
        # (paths, stack frames and Lark's ordering of expected tokens vary).
        for diagnostic in diagnostics:
            self.assertIn(diagnostic, result.stderr)

    def test_repeated_alias_definition(self):
        self.assert_script_error(
            "main: f\nf: id\nf: k_1\n", "two defs of", "fname='f'"
        )

    def test_repeated_compound_definition(self):
        self.assert_script_error(
            "main: f\nf: comp id id\nf: pair id id\n",
            "Repeated, inconsistent definitions for function 'f'",
        )

    def test_unknown_operator(self):
        self.assert_script_error(
            "main: combine id k_1\n", "Unexpected token", "k_1"
        )

    def test_operators_with_missing_operands(self):
        for definition in ("comp id", "pair id", "mu"):
            with self.subTest(definition=definition):
                self.assert_script_error(
                    f"main: {definition}\n", "Unexpected token", "$END"
                )

    def test_undefined_function(self):
        self.assert_script_error(
            "main: comp id missing\n",
            "Function missing undefined but required by main.",
        )

    def test_definition_loop(self):
        self.assert_script_error(
            "main: f\nf: g\ng: f\n",
            "Function 'f' belongs to a disallowed definition loop.",
        )

    def test_reserved_generated_name(self):
        self.assert_script_error(
            "main: ___2\n", "Error: name ___2 is disallowed."
        )

    def test_missing_main(self):
        self.assert_script_error(
            "f: id\n", "Function main not found but required by"
        )

    def test_empty_script(self):
        self.assert_script_error("", "Unexpected token", "$END")

    def test_valid_forward_definition(self):
        result = self.run_script("main: f\nf: id\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "7")
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
