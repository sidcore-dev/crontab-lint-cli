import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from crontab_lint_cli.cli import main


class TestCli(unittest.TestCase):
    def test_valid_file_exits_zero(self) -> None:
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "cron")
            Path(path).write_text("*/5 * * * * /bin/true\n")
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([path])
            self.assertEqual(code, 0)
            self.assertIn("OK", out.getvalue())

    def test_invalid_file_exits_one_with_line_number(self) -> None:
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "cron")
            Path(path).write_text("60 * * * * /bin/true\n")
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([path])
            self.assertEqual(code, 1)
            self.assertIn(f"{path}:1:", out.getvalue())

    def test_missing_file_exits_two(self) -> None:
        code = main(["/no/such/crontab/file"])
        self.assertEqual(code, 2)

    def test_reads_from_stdin(self) -> None:
        out = io.StringIO()
        with patch("sys.stdin", io.StringIO("* * * * * echo hi\n")):
            with redirect_stdout(out):
                code = main([])
        self.assertEqual(code, 0)
        self.assertIn("<stdin>", out.getvalue())


if __name__ == "__main__":
    unittest.main()
