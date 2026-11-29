"""Finds the expiry date in messy OCR text."""
import re
from datetime import datetime

MONTHS = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
_FIX = {"O": "0", "o": "0", "Q": "0", "I": "1", "l": "1", "|": "1", "S": "5"}

KEY = r"(?:EXP(?:IRY|IRES)?|\bE\.D|USE\s*BEFORE|BEST\s*BEFORE)\.?\s*(?:DATE)?\s*[:.\-]?\s*"
NUM = r"(\d{1,2})\s*[/\-.\s]\s*(\d{4}|\d{2})\b"
MON = r"([A-Z]{3})[A-Z]*\s*[/\-.,\s]*\s*(\d{4}|\d{2})\b"
COMPACT = r"(\d{2})(\d{2})\b"


def fix_digits(s):
    """OCR reads 0 as O, 1 as l/I, 5 as S. Fix those only when next to a digit."""
    return re.sub(r"(?<=\d)[OoQIl|S]|[OoQIl|S](?=\d)", lambda m: _FIX[m.group()], s)


def _ok(month, year):
    return 1 <= month <= 12 and 2000 <= year <= 2100


def _year(y):
    return y + 2000 if y < 100 else y


def find_expiry(raw):
    """Return (month, year, how) or None.  how = 'keyword' or 'guessed'."""
    t = fix_digits(raw).upper()
    found = []

    for k in re.finditer(KEY, t):
        rest = t[k.end():k.end() + 25]
        m = re.match(NUM, rest)
        if m and _ok(int(m.group(1)), _year(int(m.group(2)))):
            found.append((int(m.group(1)), _year(int(m.group(2)))))
            continue
        m = re.match(MON, rest)
        if m and m.group(1) in MONTHS and _ok(MONTHS[m.group(1)], _year(int(m.group(2)))):
            found.append((MONTHS[m.group(1)], _year(int(m.group(2)))))
            continue
        m = re.match(COMPACT, rest)
        if m and _ok(int(m.group(1)), _year(int(m.group(2)))):
            found.append((int(m.group(1)), _year(int(m.group(2)))))

    if found:
        month, year = max(found, key=lambda d: (d[1], d[0]))
        return month, year, "keyword"

    # no EXP word: take the latest date-looking text (expiry comes after MFG)
    guess = []
    for m in re.finditer(r"\b(\d{1,2})\s*[/\-]\s*(\d{4}|\d{2})\b", t):
        if _ok(int(m.group(1)), _year(int(m.group(2)))):
            guess.append((int(m.group(1)), _year(int(m.group(2)))))
    for m in re.finditer(r"\b(" + "|".join(MONTHS) + r")[A-Z]*[\s/\-.]*(\d{4})\b", t):
        if _ok(MONTHS[m.group(1)], int(m.group(2))):
            guess.append((MONTHS[m.group(1)], int(m.group(2))))
    if guess:
        month, year = max(guess, key=lambda d: (d[1], d[0]))
        return month, year, "guessed"
    return None


def is_expired(month, year):
    now = datetime.now()
    return (year, month) < (now.year, now.month)   # valid through the end of its month