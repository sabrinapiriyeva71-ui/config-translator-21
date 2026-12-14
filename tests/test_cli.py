"""Проверки реального CLI в отдельном процессе."""

import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path


def run_cli(arguments, data=b""):
    """Вызвать точку входа с переданными аргументами и байтами stdin."""
    return subprocess.run(
        [sys.executable, "-m", "conf21", *arguments],
        input=data, capture_output=True, check=False,
    )


class CliTests(unittest.TestCase):
    """Проверить stdin, ключи запуска, сообщения и файловые операции."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.output = self.root / "результат с пробелами.toml"

    def test_output_flags_and_utf8_bom(self):
        for flag in ["-o", "--output"]:
            with self.subTest(flag=flag):
                result = run_cli([flag, self.output],
                                 "$[a:q(Ёж)]".encode("utf-8-sig"))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual((result.stdout, result.stderr), (b"", b""))
                with self.output.open("rb") as stream:
                    self.assertEqual(tomllib.load(stream), {"a": "Ёж"})

    def test_invalid_input_preserves_output(self):
        self.output.write_bytes(b"old = 1\n")
        result = run_cli(["-o", self.output], b"$[x:01]")
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"^", result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(self.output.read_bytes(), b"old = 1\n")

    def test_invalid_encoding_creates_no_file(self):
        result = run_cli(["-o", self.output], b"\xff\xfe")
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"UTF-8", result.stderr)
        self.assertFalse(self.output.exists())

    def test_missing_output_option_and_help(self):
        self.assertEqual(run_cli([]).returncode, 2)
        help_result = run_cli(["--help"])
        self.assertEqual(help_result.returncode, 0)
        self.assertIn(b"--output", help_result.stdout)

    def test_failed_replace_leaves_no_temporary_file(self):
        self.output.mkdir()
        result = run_cli(["-o", self.output], b"1")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(list(self.root.iterdir()), [self.output])
        self.assertTrue(self.output.is_dir())

    def test_missing_parent_reports_io_error(self):
        target = self.root / "absent" / "out.toml"
        result = run_cli(["-o", target], b"1")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stderr)
        self.assertFalse(target.exists())
