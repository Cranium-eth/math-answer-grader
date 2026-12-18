import pytest

from grader import AMBIGUOUS, CORRECT, INCORRECT, NO_ANSWER, UNPARSEABLE, grade


@pytest.mark.parametrize(
    "response, reference",
    [
        ("\\boxed{42}", "42"),
        ("Working... so the result is \\boxed{42}.", "42"),
        ("Final answer: 42", "42"),
        ("final answer is x = 42.", "42"),
        ("\\boxed{\\frac{1}{2}}", "0.5"),
        ("\\boxed{0.5}", "\\frac{1}{2}"),
        ("\\boxed{42} and again \\boxed{42.0}", "42"),
    ],
)
def test_correct_answers_pass(response, reference):
    assert grade(response, reference).label == CORRECT


def test_wrong_answer_fails():
    verdict = grade("\\boxed{41}", "42")
    assert verdict.label == INCORRECT
    assert verdict.extracted == "41"


def test_missing_answer():
    assert grade("I don't know.", "42").label == NO_ANSWER


def test_conflicting_answers_are_ambiguous():
    assert grade("\\boxed{41} or \\boxed{42}", "42").label == AMBIGUOUS


def test_boxed_takes_priority_over_final_answer_line():
    assert grade("Final answer: 42\n\\boxed{41}", "42").label == INCORRECT


def test_nested_braces_inside_box():
    assert grade("\\boxed{\\frac{84}{2}}", "42").label == CORRECT


def test_unbalanced_braces_do_not_crash():
    assert grade("\\boxed{42", "42").label == UNPARSEABLE


def test_tfrac_is_read_as_a_fraction():
    assert grade("\\boxed{\\tfrac{1}{2}}", "0.5").label == CORRECT


def test_bad_reference_raises():
    with pytest.raises(ValueError):
        grade("\\boxed{1}", "not a number")


def test_passed_property():
    assert grade("\\boxed{3}", "3").passed
    assert not grade("\\boxed{4}", "3").passed
