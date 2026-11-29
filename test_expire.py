"""Tests expiry.py with typed text (no photos needed)."""
from expiry import find_expiry, is_expired

samples = [
    ("Metformin 500mg MFG 01/2025 EXP 03/2027",    (3, 2027)),
    ("METFORM1N 5OOmg Exp 03/2O27 B.No A12",       (3, 2027)),
    ("Paracetamol IP 650 Exp: MAR 2027 B.No A123", (3, 2027)),
    ("DOLO 650 EXP. 11-24 MRP 30",                 (11, 2024)),
    ("Cetirizlne 10mg EXPIRY 7 2026",              (7, 2026)),
    ("AZlTHROMYCIN 500 Exp. Date: DEC-2025",       (12, 2025)),
    ("Pantoprazo1e DSR EXP0327",                   (3, 2027)),
    ("Amoxicillin 500 mg MFG 05/24 07/26",         (7, 2026)),
    ("Pantoprazole E.D. 05/27",                    (5, 2027)),
    ("Random text with no date",                   None),
]

passed = 0
for text, want in samples:
    r = find_expiry(text)
    got = r[:2] if r else None
    ok = got == want
    passed += ok
    status = ("EXPIRED" if is_expired(*got) else "VALID") if got else ""
    print(f"{'PASS' if ok else 'FAIL'}  {str(got):11} {status:8} <- {text}")
print(f"\n{passed}/{len(samples)} passed")
