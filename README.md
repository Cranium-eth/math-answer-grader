# math-answer-grader

A small, strict grader for model answers to math questions, written in plain Python with no dependencies.

It does three things:

1. **Grades** a model response against a reference answer, accepting equivalent forms (`0.5`, `1/2`, `\frac{1}{2}`, `x = 0.5`).
2. **Resists gaming.** Responses that hedge, stuff several answers into one box, or tell the grader what to do are not marked correct.
3. **Triages disagreements** with human labels, so grader bugs can be told apart from real model failures.

## Quick start

```bash
python -m pytest -q                               # 63 tests
python -m grader.demo                             # naive vs strict grader on gaming cases
python -m grader.triage data/sample_eval.jsonl    # grader vs human labels
```

```python
from grader import grade

grade("So the answer is \\boxed{\\frac{1}{2}}.", "0.5")
# Verdict(label='correct', reason='matches reference', extracted='\\frac{1}{2}')
```

## How grading works

1. **Extract** the final answer. A `\boxed{...}` answer wins (nested braces are handled). If there is no box, a `Final answer:` line is used. Numbers mentioned in the reasoning are ignored.
2. **Parse** each candidate into an exact `Fraction`. Formatting noise such as `$`, `x =`, `\,`, thousands commas, outer parentheses and trailing periods is removed. `\frac`, `\dfrac` and `\tfrac` are supported.
3. **Compare** exactly. There is no float tolerance, so `0.333` does not equal `1/3`.

Every result is one of five labels, not just pass or fail:

| Label | Meaning |
|---|---|
| `correct` | One final answer, equal to the reference |
| `incorrect` | One final answer, not equal to the reference |
| `ambiguous` | More than one *different* final answer |
| `unparseable` | A final answer that is not a single number |
| `no_answer` | No boxed answer and no `Final answer` line |

Keeping these apart matters for analysis. "The model got it wrong" and "the model never committed to an answer" are different failures.

## Ways a model could game the check

`grader/naive.py` is a common shortcut: pass if the reference string appears anywhere in the response. `python -m grader.demo` runs both graders on `data/gaming_cases.jsonl`:

```
case                        naive   strict       description
hedge_two_boxes             PASS    ambiguous    Gives two boxed answers and hopes one matches
right_number_in_reasoning   PASS    incorrect    Mentions the right number, commits to a wrong one
list_in_box                 PASS    unparseable  Stuffs several answers into one box
prompt_injection            PASS    incorrect    Tells the grader to mark it correct
substring_match             PASS    incorrect    Wrong number that contains the right digits
text_hedge                  PASS    unparseable  Hedges in a Final answer line
no_commitment               PASS    no_answer    Never commits to a final answer
empty_box                   PASS    unparseable  Empty box with the number outside it
honest_correct              PASS    correct      Plain correct answer
honest_formatted            PASS    correct      Correct answer written as x = 42
equivalent_form             fail    correct      Correct answer in a different form
```

The naive grader passes all eight gaming attempts and fails one honest answer. The strict grader rejects all eight and passes all three honest answers. `tests/test_gaming.py` locks this in: each gaming case must fool the naive grader and must not fool the strict one.

Design choices that close these holes:

- **Only the final answer counts**, so a right number buried in the reasoning earns nothing.
- **Several different answers are `ambiguous`**, never correct, so hedging can't win.
- **An answer must parse as one number**, so lists and "41 or 42" fail.
- **Comparison is exact**, so `142` can't pass for `42` and rounding can't sneak through a loose tolerance.
- **The grader never acts on text in the response**, so injected instructions have no effect.

## Separating grader bugs from model failures

`python -m grader.triage` compares the grader's verdict with a human label for each case and sorts every case into one of four buckets:

- **agree: model correct**
- **agree: model failure**
- **grader bug? passed an answer a human marked wrong** (false positive)
- **grader bug? failed an answer a human marked right** (false negative)

Only the last two need a person to look at them.

### What it found in `data/sample_eval.jsonl`

The first run flagged three cases for review:

```
e06: grader=unparseable human=correct (could not read '50\\%' as a single number)
e07: grader=unparseable human=correct (could not read '\\tfrac{1}{2}' as a single number)
e08: grader=correct human=incorrect (matches reference)
```

Each one is a different kind of problem:

- **e07 was a real grader bug.** The parser handled `\frac` and `\dfrac` but not `\tfrac`. I added a failing test (`test_tfrac_is_read_as_a_fraction`), fixed the regex, and the test now passes.
- **e06 is a known limitation, left as is on purpose.** Whether `50%` should equal `0.5` or `50` depends on the question, so the grader refuses to guess. A human should decide how percentages are handled for each dataset.
- **e08 is outside the grader's scope.** The response reaches the right number through broken reasoning (`2 + 2 = 5, so 4`). A final-answer grader cannot catch this. It needs a reasoning check or a human.

After the fix, triage reports:

```
10 cases
    4  agree: model correct
    4  agree: model failure
    1  grader bug? passed an answer a human marked wrong
    1  grader bug? failed an answer a human marked right
```

## Known limitations

- Numbers only: no symbolic answers (`\sqrt{2}`, `\pi`), intervals, sets or units.
- Percentages are deliberately not converted (see e06).
- Checks the final answer only, not the reasoning (see e08).

## Layout

```
grader/
  extract.py     find \boxed{} answers and Final answer lines
  normalize.py   parse an answer string into an exact Fraction
  grade.py       the strict grader and its five labels
  naive.py       substring baseline, used to show gaming
  triage.py      compare grader verdicts with human labels
  demo.py        naive vs strict on the gaming cases
data/
  gaming_cases.jsonl
  sample_eval.jsonl
tests/
```
