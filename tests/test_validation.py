
import unittest
from datetime import date

from services.validation import (
    validate_required_text,
    validate_optional_text,
    validate_positive_integer,
    validate_non_negative_number,
    validate_choice,
    validate_date,
)


class TestValidation(unittest.TestCase):

    def test_required_text_valid(self):
        self.assertEqual(
            validate_required_text("  Two Sum  ", "Title"),
            "Two Sum"
        )

    def test_required_text_empty(self):
        with self.assertRaises(ValueError):
            validate_required_text("   ", "Title")

    def test_required_text_too_long(self):
        with self.assertRaises(ValueError):
            validate_required_text("A" * 11, "Title", 10)

    def test_optional_text_valid(self):
        self.assertEqual(
            validate_optional_text("  Notes  ", "Notes"),
            "Notes"
        )

    def test_optional_text_none(self):
        self.assertEqual(
            validate_optional_text(None, "Notes"),
            ""
        )

    def test_optional_text_too_long(self):
        with self.assertRaises(ValueError):
            validate_optional_text("A" * 11, "Notes", 10)

    def test_positive_integer_valid(self):
        self.assertEqual(
            validate_positive_integer(5, "Attempts"),
            5
        )

    def test_positive_integer_zero(self):
        with self.assertRaises(ValueError):
            validate_positive_integer(0, "Attempts")

    def test_positive_integer_invalid(self):
        with self.assertRaises(ValueError):
            validate_positive_integer("abc", "Attempts")

    def test_positive_integer_decimal(self):
        with self.assertRaises(ValueError):
            validate_positive_integer(2.5, "Attempts")

    def test_non_negative_number_valid(self):
        self.assertEqual(
            validate_non_negative_number(2.5, "Time"),
            2.5
        )

    def test_non_negative_number_negative(self):
        with self.assertRaises(ValueError):
            validate_non_negative_number(-1, "Time")

    def test_choice_valid(self):
        self.assertEqual(
            validate_choice("Easy", "Difficulty", ["Easy", "Medium", "Hard"]),
            "Easy"
        )

    def test_choice_invalid(self):
        with self.assertRaises(ValueError):
            validate_choice(
                "Extreme",
                "Difficulty",
                ["Easy", "Medium", "Hard"]
            )

    def test_date_valid(self):
        self.assertEqual(
            validate_date("2026-12-22", "Start date"),
            date(2026, 12, 22)
        )

    def test_date_invalid(self):
        with self.assertRaises(ValueError):
            validate_date("not-a-date", "Start date")


if __name__ == "__main__":
    unittest.main()
