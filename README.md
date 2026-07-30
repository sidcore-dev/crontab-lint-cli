# crontab-lint-cli

A small, dependency-free command-line tool that validates the syntax of
every entry in a crontab file, reporting exact line numbers for anything
that's broken.

## Why

A typo in a crontab (`60 * * * *`, `* * * 13 *`, a missing field) fails
silently — cron just skips the malformed line, and you find out days
later that a backup job never ran. `crontab-lint-cli` checks the whole
file up front so you can catch that before it's installed.

This tool validates *syntax* across a file (field counts, ranges, step
and range notation) — it does not explain or predict when a valid entry
will actually run; that's a separate concern.

## Install

```bash
pip install .
```

This installs a `crontab-lint-cli` command on your PATH.

## Usage

```bash
crontab-lint-cli mycrontab
```

Example output for a file with problems:

```
mycrontab:2: minute: '60' out of range (0-59)
mycrontab:4: expected 5 time fields + command, got 4 field(s)
mycrontab:6: month: invalid value 'Jann'
crontab-lint-cli: 3 problem(s) found in mycrontab
```

Example output for a clean file:

```
crontab-lint-cli: mycrontab: OK
```

With no file argument, it reads from stdin:

```bash
crontab -l | crontab-lint-cli
```

Blank lines and lines starting with `#` are ignored, matching normal
crontab conventions. Numeric fields, `*`, ranges (`1-5`), steps (`*/15`,
`1-10/2`), comma lists (`1,15,30`), and month/weekday names (`MON-FRI`,
`JAN`) are all supported.

### Exit codes

- `0` — every entry in the file is syntactically valid
- `1` — one or more entries have a syntax error
- `2` — the input file couldn't be read

## Development

```bash
pip install -e .
python -m unittest discover -s tests -v
```

## License

All rights reserved. This code is public for viewing and reference only —
no license is granted to use, copy, modify, or redistribute it. See
[LICENSE](LICENSE) for details.
