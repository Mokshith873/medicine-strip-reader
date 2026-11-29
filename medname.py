"""Finds the medicine name in messy OCR text (fixes spelling mistakes)."""
import os
import re
import csv
from rapidfuzz import process, fuzz, utils

HERE = os.path.dirname(os.path.abspath(__file__))

NAMES = []
with open(os.path.join(HERE, "medicines.csv"), newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        parts = (row.get("name") or "").split()
        if parts:
            NAMES.append(parts[0])          # first word only, e.g. "Dolo 650" -> "Dolo"


def find_medicine(text, threshold=78):
    """Return (name, score) of the best match, or None."""
    best = None
    for word in re.findall(r"[A-Za-z0-9]{4,}", text):
        for variant in {word, re.sub(r"\d+", "", word)}:        # DOLO650 -> DOLO
            if len(variant) < 4 or sum(c.isalpha() for c in variant) < 3:
                continue
            m = process.extractOne(variant, NAMES, scorer=fuzz.ratio,
                                   processor=utils.default_process,
                                   score_cutoff=threshold)
            if m and (best is None or m[1] > best[1]):
                best = (m[0], round(m[1]))
    return best
