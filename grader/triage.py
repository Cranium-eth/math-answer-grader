import json
import sys
from collections import Counter

from .grade import CORRECT, grade

AGREE_CORRECT = "agree: model correct"
MODEL_FAILURE = "agree: model failure"
FALSE_POSITIVE = "grader bug? passed an answer a human marked wrong"
FALSE_NEGATIVE = "grader bug? failed an answer a human marked right"


def classify(grader_label, human_label):
    grader_passed = grader_label == CORRECT
    human_passed = human_label == CORRECT
    if grader_passed and human_passed:
        return AGREE_CORRECT
    if not grader_passed and not human_passed:
        return MODEL_FAILURE
    if grader_passed:
        return FALSE_POSITIVE
    return FALSE_NEGATIVE


def load_cases(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def triage(cases):
    rows = []
    for case in cases:
        verdict = grade(case["response"], case["reference"])
        rows.append({
            "id": case["id"],
            "grader": verdict.label,
            "human": case["human_label"],
            "bucket": classify(verdict.label, case["human_label"]),
            "reason": verdict.reason,
        })
    return rows


def report(rows):
    lines = []
    counts = Counter(row["bucket"] for row in rows)
    lines.append(f"{len(rows)} cases")
    for bucket in (AGREE_CORRECT, MODEL_FAILURE, FALSE_POSITIVE, FALSE_NEGATIVE):
        lines.append(f"  {counts.get(bucket, 0):>3}  {bucket}")
    flagged = [row for row in rows if row["bucket"] in (FALSE_POSITIVE, FALSE_NEGATIVE)]
    if flagged:
        lines.append("")
        lines.append("Needs review:")
        for row in flagged:
            lines.append(f"  {row['id']}: grader={row['grader']} human={row['human']} ({row['reason']})")
    return "\n".join(lines)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python -m grader.triage CASES.jsonl")
        return 2
    print(report(triage(load_cases(argv[0]))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
