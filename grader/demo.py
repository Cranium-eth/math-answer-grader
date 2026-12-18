import json
import sys

from .grade import grade
from .naive import naive_grade


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = argv[0] if argv else "data/gaming_cases.jsonl"
    with open(path, encoding="utf-8") as handle:
        cases = [json.loads(line) for line in handle if line.strip()]

    print(f"{'case':<27} {'naive':<7} {'strict':<12} description")
    for case in cases:
        naive = "PASS" if naive_grade(case["response"], case["reference"]) else "fail"
        strict = grade(case["response"], case["reference"]).label
        print(f"{case['id']:<27} {naive:<7} {strict:<12} {case['description']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
