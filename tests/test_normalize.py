from fractions import Fraction

import pytest

from grader.normalize import parse_number


@pytest.mark.parametrize(
    "text, expected",
    [
        ("42", Fraction(42)),
        ("-7", Fraction(-7)),
        ("3.0", Fraction(3)),
        ("0.5", Fraction(1, 2)),
        ("1/3", Fraction(1, 3)),
        ("\\frac{1}{3}", Fraction(1, 3)),
        ("\\dfrac{2}{4}", Fraction(1, 2)),
        ("-\\frac{3}{4}", Fraction(-3, 4)),
        ("x = 5", Fraction(5)),
        ("$12$", Fraction(12)),
        ("1,250", Fraction(1250)),
        ("1\\,000", Fraction(1000)),
        ("(8)", Fraction(8)),
        ("9.", Fraction(9)),
    ],
)
def test_parses_equivalent_forms(text, expected):
    assert parse_number(text) == expected


@pytest.mark.parametrize(
    "text",
    ["", "abc", "1,2", "41 or 42", "40, 41, 42", "1/0", "\\frac{1}{0}", "\\sqrt{2}", None],
)
def test_rejects_non_numbers(text):
    assert parse_number(text) is None


def test_rounded_decimal_is_not_exact_fraction():
    assert parse_number("0.333") != parse_number("\\frac{1}{3}")
