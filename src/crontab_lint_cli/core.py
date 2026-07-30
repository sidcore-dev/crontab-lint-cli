"""Core crontab syntax validation logic for crontab-lint-cli."""
from __future__ import annotations

# (field name, min, max, name->number aliases or None)
FIELD_SPECS: list[tuple[str, int, int, dict[str, int] | None]] = [
    ("minute", 0, 59, None),
    ("hour", 0, 23, None),
    ("day of month", 1, 31, None),
    (
        "month",
        1,
        12,
        {
            "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
            "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
        },
    ),
    (
        "day of week",
        0,
        7,
        {"sun": 0, "mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6},
    ),
]


def _resolve_token(token: str, names: dict[str, int] | None) -> int | None:
    """Convert a single numeric-or-name cron token to an int, or None if invalid."""
    if names and token.lower() in names:
        return names[token.lower()]
    if token.isdigit():
        return int(token)
    return None


def validate_field(value: str, field_name: str, min_v: int, max_v: int, names: dict[str, int] | None = None) -> list[str]:
    """Validate one cron field (may be a comma-separated list of items).

    Returns a list of human-readable error strings (empty if the field is valid).
    """
    if value == "":
        return [f"{field_name}: empty field"]

    errors: list[str] = []
    for part in value.split(","):
        if part == "":
            errors.append(f"{field_name}: empty item in comma list ('{value}')")
            continue

        if "/" in part:
            base, _, step_str = part.partition("/")
            if step_str == "" or not step_str.isdigit() or int(step_str) == 0:
                errors.append(f"{field_name}: invalid step '{part}'")
                continue
        else:
            base = part

        if base == "*":
            continue

        if "-" in base:
            lo_str, _, hi_str = base.partition("-")
            lo = _resolve_token(lo_str, names)
            hi = _resolve_token(hi_str, names)
            if lo is None or hi is None:
                errors.append(f"{field_name}: invalid range '{base}'")
                continue
            if not (min_v <= lo <= max_v) or not (min_v <= hi <= max_v):
                errors.append(f"{field_name}: '{base}' out of range ({min_v}-{max_v})")
                continue
            if lo > hi:
                errors.append(f"{field_name}: range '{base}' start is greater than end")
                continue
        else:
            single = _resolve_token(base, names)
            if single is None:
                errors.append(f"{field_name}: invalid value '{base}'")
                continue
            if not (min_v <= single <= max_v):
                errors.append(f"{field_name}: '{base}' out of range ({min_v}-{max_v})")
                continue

    return errors


def validate_line(line: str) -> list[str]:
    """Validate one crontab entry line (already stripped, non-comment, non-blank).

    Returns a list of error strings (empty if the line is valid).
    """
    fields = line.split(None, 5)
    if len(fields) < 6:
        return [f"expected 5 time fields + command, got {len(fields)} field(s)"]

    errors: list[str] = []
    for (name, min_v, max_v, names), value in zip(FIELD_SPECS, fields[:5]):
        errors.extend(validate_field(value, name, min_v, max_v, names))

    if not fields[5].strip():
        errors.append("command: empty command")

    return errors


def lint(content: str) -> list[tuple[int, str]]:
    """Validate an entire crontab file's contents.

    Blank lines and lines starting with '#' are ignored. Returns a list of
    (line_number, error_message) pairs, one per problem found; line numbers
    are 1-based. An empty list means the file is entirely valid.
    """
    problems: list[tuple[int, str]] = []
    for lineno, raw_line in enumerate(content.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        for error in validate_line(stripped):
            problems.append((lineno, error))
    return problems
