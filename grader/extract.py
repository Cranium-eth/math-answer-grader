import re

BOXED_TOKEN = "\\boxed{"
FINAL_ANSWER_RE = re.compile(r"final answer\s*(?:is)?\s*[:=]?\s*(.+)", re.IGNORECASE)


class UnbalancedBraces(ValueError):
    pass


def find_boxed(text):
    results = []
    position = 0
    while True:
        start = text.find(BOXED_TOKEN, position)
        if start == -1:
            return results
        index = start + len(BOXED_TOKEN)
        depth = 1
        while index < len(text) and depth:
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
            index += 1
        if depth:
            raise UnbalancedBraces(text[start:start + 40])
        results.append(text[start + len(BOXED_TOKEN):index - 1].strip())
        position = index


def find_final_answer_lines(text):
    answers = []
    for line in text.splitlines():
        match = FINAL_ANSWER_RE.search(line)
        if match:
            answers.append(match.group(1).strip().rstrip("."))
    return answers


def extract_candidates(text):
    boxed = find_boxed(text)
    if boxed:
        return boxed
    return find_final_answer_lines(text)
