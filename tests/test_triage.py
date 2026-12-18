from pathlib import Path

from grader.triage import (
    AGREE_CORRECT,
    FALSE_NEGATIVE,
    FALSE_POSITIVE,
    MODEL_FAILURE,
    classify,
    load_cases,
    report,
    triage,
)

SAMPLE = Path(__file__).parent.parent / "data" / "sample_eval.jsonl"


def test_classify_all_four_buckets():
    assert classify("correct", "correct") == AGREE_CORRECT
    assert classify("incorrect", "incorrect") == MODEL_FAILURE
    assert classify("no_answer", "incorrect") == MODEL_FAILURE
    assert classify("correct", "incorrect") == FALSE_POSITIVE
    assert classify("unparseable", "correct") == FALSE_NEGATIVE


def test_sample_eval_flags_known_cases():
    rows = {row["id"]: row for row in triage(load_cases(SAMPLE))}
    assert rows["e06"]["bucket"] == FALSE_NEGATIVE
    assert rows["e08"]["bucket"] == FALSE_POSITIVE
    assert rows["e02"]["bucket"] == MODEL_FAILURE
    assert rows["e10"]["bucket"] == MODEL_FAILURE


def test_report_lists_cases_needing_review():
    text = report(triage(load_cases(SAMPLE)))
    assert "Needs review" in text
    assert "e06" in text
