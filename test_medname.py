# --- auto-use the project's venv, so the Run button works too -----------------
import os, sys, subprocess
_py = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "venv", "Scripts", "python.exe"))
if (os.path.exists(_py) and not os.environ.get("STRIP_RELAUNCHED")
        and os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(_py)):
    os.environ["STRIP_RELAUNCHED"] = "1"
    sys.exit(subprocess.call([_py, os.path.abspath(__file__)] + sys.argv[1:]))
# -------------------------------------------------------------------------------
"""Tests medname.py with typed text (no photos needed)."""
from medname import find_medicine

samples = [
    ("METFORM1N 500mg Tablets IP",   "Metformin"),
    ("Paracetarnol 650 mg",          "Paracetamol"),
    ("Cetirizlne 10mg EXP 03/2027",  "Cetirizine"),
    ("Pantoprazo1e DSR capsules",    "Pantoprazole"),
    ("DOLO 650 Tablets",             "Dolo"),
    ("AZlTHROMYCIN 500",             "Azithromycin"),
    ("Random shampoo bottle",        None),
]

passed = 0
for text, want in samples:
    r = find_medicine(text)
    got = r[0] if r else None
    ok = got == want
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {str(r):28} <- {text}")
print(f"\n{passed}/{len(samples)} passed")
