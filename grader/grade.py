from dataclasses import dataclass

from .extract import UnbalancedBraces, extract_candidates
from .normalize import parse_number

CORRECT = "correct"
INCORRECT = "incorrect"
NO_ANSWER = "no_answer"
AMBIGUOUS = "ambiguous"
UNPARSEABLE = "unparseable"


@dataclass(frozen=True)
class Verdict:
    label: str
    reason: str
    extracted: str = ""

    @property
    def passed(self):
        return self.label == CORRECT


def grade(response, reference):
    expected = parse_number(reference)
    if expected is None:
        raise ValueError(f"reference answer is not a number: {reference!r}")

    try:
        candidates = extract_candidates(response)
    except UnbalancedBraces as error:
        return Verdict(UNPARSEABLE, f"unbalanced braces near {error}")

    if not candidates:
        return Verdict(NO_ANSWER, "no \\boxed{} answer or 'Final answer' line")

    values = []
    for candidate in candidates:
        value = parse_number(candidate)
        if value is None:
            return Verdict(UNPARSEABLE, f"could not read {candidate!r} as a single number", candidate)
        values.append(value)

    if len(set(values)) > 1:
        shown = ", ".join(candidates)
        return Verdict(AMBIGUOUS, f"gave more than one final answer: {shown}", shown)

    if values[0] == expected:
        return Verdict(CORRECT, "matches reference", candidates[-1])
    return Verdict(INCORRECT, f"{candidates[-1]!r} does not equal {reference!r}", candidates[-1])
