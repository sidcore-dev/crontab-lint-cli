import unittest

from crontab_lint_cli.core import lint, validate_field, validate_line


class TestValidateField(unittest.TestCase):
    def test_wildcard_is_valid(self) -> None:
        self.assertEqual(validate_field("*", "minute", 0, 59), [])

    def test_in_range_value_is_valid(self) -> None:
        self.assertEqual(validate_field("30", "minute", 0, 59), [])

    def test_out_of_range_value_is_invalid(self) -> None:
        errors = validate_field("60", "minute", 0, 59)
        self.assertEqual(len(errors), 1)

    def test_step_syntax_is_valid(self) -> None:
        self.assertEqual(validate_field("*/15", "minute", 0, 59), [])

    def test_zero_step_is_invalid(self) -> None:
        errors = validate_field("*/0", "minute", 0, 59)
        self.assertEqual(len(errors), 1)

    def test_range_is_valid(self) -> None:
        self.assertEqual(validate_field("1-5", "hour", 0, 23), [])

    def test_reversed_range_is_invalid(self) -> None:
        errors = validate_field("5-1", "hour", 0, 23)
        self.assertEqual(len(errors), 1)

    def test_comma_list_is_valid(self) -> None:
        self.assertEqual(validate_field("1,15,30", "minute", 0, 59), [])

    def test_named_month_range_is_valid(self) -> None:
        names = {"jan": 1, "feb": 2, "mar": 3}
        self.assertEqual(validate_field("JAN-MAR", "month", 1, 12, names), [])

    def test_unknown_name_is_invalid(self) -> None:
        names = {"jan": 1}
        errors = validate_field("Jann", "month", 1, 12, names)
        self.assertEqual(len(errors), 1)


class TestValidateLine(unittest.TestCase):
    def test_valid_line(self) -> None:
        self.assertEqual(validate_line("*/15 * * * * echo hi"), [])

    def test_too_few_fields(self) -> None:
        errors = validate_line("* * * echo hi")
        self.assertEqual(len(errors), 1)
        self.assertIn("expected 5 time fields", errors[0])

    def test_empty_command_flagged(self) -> None:
        errors = validate_line("* * * * *  ")
        self.assertTrue(any("command" in e for e in errors))


class TestLint(unittest.TestCase):
    def test_clean_file_has_no_problems(self) -> None:
        content = "# comment\n\n*/5 * * * * /bin/true\n0 0 * * 0 /bin/backup\n"
        self.assertEqual(lint(content), [])

    def test_reports_line_numbers(self) -> None:
        content = "0 0 * * * ok\n60 0 * * * bad\n"
        problems = lint(content)
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0][0], 2)

    def test_ignores_comments_and_blanks(self) -> None:
        content = "# 99 99 99 99 99 not a real entry\n\n0 0 1 1 * echo hi\n"
        self.assertEqual(lint(content), [])


if __name__ == "__main__":
    unittest.main()
