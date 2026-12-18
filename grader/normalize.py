import re
from fractions import Fraction

LATEX_FRAC_RE = re.compile(r"^(-?)\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}$")
VARIABLE_PREFIX_RE = re.compile(r"^[a-zA-Z]\s*=\s*")
THOUSANDS_RE = re.compile(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$")
NOISE = ["$", "\\left", "\\right", "\\,", "\\!", "\\ ", " "]


def clean(text):
    text = text.strip()
    for token in NOISE:
        text = text.replace(token, "")
    text = VARIABLE_PREFIX_RE.sub("", text)
    text = text.rstrip(".")
    if text.startswith("(") and text.endswith(")") and text.count("(") == 1:
        text = text[1:-1]
    if THOUSANDS_RE.match(text):
        text = text.replace(",", "")
    return text


def parse_number(text):
    if text is None:
        return None
    text = clean(text)
    if not text:
        return None
    match = LATEX_FRAC_RE.match(text)
    if match:
        sign, top, bottom = match.groups()
        top_value = parse_number(top)
        bottom_value = parse_number(bottom)
        if top_value is None or bottom_value is None or bottom_value == 0:
            return None
        value = top_value / bottom_value
        return -value if sign else value
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None
