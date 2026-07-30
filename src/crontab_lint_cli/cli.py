"""Command-line entry point for crontab-lint-cli."""
from __future__ import annotations

import argparse
import sys

from .core import lint


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="crontab-lint-cli",
        description="Validate the syntax of every entry in a crontab file.",
    )
    parser.add_argument("file", nargs="?", help="Crontab file to check (default: read from stdin)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as fh:
                content = fh.read()
        except OSError as exc:
            print(f"crontab-lint-cli: error: {exc}", file=sys.stderr)
            return 2
        source = args.file
    else:
        content = sys.stdin.read()
        source = "<stdin>"

    problems = lint(content)

    if not problems:
        print(f"crontab-lint-cli: {source}: OK")
        return 0

    for lineno, message in problems:
        print(f"{source}:{lineno}: {message}")
    print(f"crontab-lint-cli: {len(problems)} problem(s) found in {source}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
