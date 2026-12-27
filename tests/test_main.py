import errno
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch


REPO_DIR = Path(__file__).resolve().parents[1]


class BookBotTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def run_python(self, *args):
        return subprocess.run(
            [sys.executable, *args],
            cwd=REPO_DIR,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            capture_output=True,
            timeout=10,
        )

    def assert_report(self, result, path, words, frequencies):
        expected = (
            "============ BOOKBOT ============\n"
            f"Analyzing book found at {path}...\n"
            "----------- Word Count ----------\n"
            f"Found {words} total words\n"
            "--------- Character Count -------\n"
            f"{frequencies}"
            "============= END ===============\n"
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, expected.replace("\n", os.linesep).encode("utf-8"))
        self.assertEqual(result.stderr, b"")

    def assert_failure(self, result, diagnostic):
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertIn(diagnostic.encode("utf-8"), result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def test_utf8_report_matches_baseline(self):
        path = self.directory / "synthetic book.txt"
        path.write_text("B a b A\tÉé!\n7 ß\n", encoding="utf-8")
        result = self.run_python("main.py", str(path))
        self.assert_report(result, path, 7, "b: 2\na: 2\né: 2\nß: 1\n")

    def test_only_leading_utf8_bom_is_removed(self):
        from main import get_book_text

        path = self.directory / "bom.txt"
        text = " ÉÉ \ufeff\n"
        path.write_bytes(text.encode("utf-8-sig"))
        self.assertEqual(get_book_text(path), text)
        result = self.run_python("main.py", str(path))
        self.assert_report(result, path, 2, "é: 2\n")

    def test_empty_file(self):
        path = self.directory / "empty.txt"
        path.write_bytes(b"")
        result = self.run_python("main.py", str(path))
        self.assert_report(result, path, 0, "")

    def test_bom_only_file(self):
        path = self.directory / "bom-only.txt"
        path.write_bytes(b"\xef\xbb\xbf")
        result = self.run_python("main.py", str(path))
        self.assert_report(result, path, 0, "")

    def test_newlines_are_normalized(self):
        from main import get_book_text

        path = self.directory / "newlines.txt"
        path.write_bytes(b"one\r\ntwo\nthree\rfour\r")
        self.assertEqual(get_book_text(path), "one\ntwo\nthree\nfour\n")

    def test_missing_file(self):
        path = str(self.directory / "missing.txt")
        result = self.run_python("main.py", path)
        self.assert_failure(result, f"Error reading {path!r}:")

    def test_directory_input(self):
        path = str(self.directory)
        result = self.run_python("main.py", path)
        self.assert_failure(result, f"Error reading {path!r}:")

    def test_invalid_utf8(self):
        path = self.directory / "invalid.txt"
        for contents in (b"\xef", b"\xef\xbb", b"Valid prefix\n\xff"):
            with self.subTest(contents=contents):
                path.write_bytes(contents)
                result = self.run_python("main.py", str(path))
                self.assert_failure(result, f"Error reading {str(path)!r}: invalid UTF-8")

    def test_permission_and_generic_os_errors(self):
        from main import main

        path = str(self.directory / "unreadable.txt")
        for error, reason in (
            (PermissionError("Permission denied"), "Permission denied"),
            (OSError(errno.EIO, "Input/output error"), "Input/output error"),
        ):
            with self.subTest(error=type(error).__name__):
                stdout, stderr = StringIO(), StringIO()
                with patch("builtins.open", side_effect=error):
                    with redirect_stdout(stdout), redirect_stderr(stderr):
                        status = main([path])
                self.assertEqual(status, 1)
                self.assertEqual(stdout.getvalue(), "")
                self.assertEqual(stderr.getvalue(), f"Error reading {path!r}: {reason}\n")

    def test_unexpected_error_propagates(self):
        from main import main

        with patch("builtins.open", side_effect=RuntimeError("unexpected failure")):
            with self.assertRaisesRegex(RuntimeError, "unexpected failure"):
                main(["unused.txt"])

    def test_invalid_argument_counts(self):
        for args in ((), ("first.txt", "second.txt")):
            with self.subTest(args=args):
                result = self.run_python("main.py", *args)
                self.assert_failure(result, "Usage: python3 main.py <path_to_book>")

    def test_import_has_no_application_side_effects(self):
        code = """
import sys
from unittest.mock import patch

sys.argv = ["main.py", sys.argv[1]]
with patch("builtins.open", side_effect=AssertionError("unexpected input read")) as opened:
    import main
    opened.assert_not_called()
print("import completed")
"""
        result = self.run_python("-c", code, str(self.directory / "unused.txt"))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"import completed" + os.linesep.encode("ascii"))
        self.assertEqual(result.stderr, b"")
