# --- auto-use the project's venv, so the Run button works too -----------------
import os, sys, subprocess
_py = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "venv", "Scripts", "python.exe"))
if (os.path.exists(_py) and not os.environ.get("STRIP_RELAUNCHED")
        and os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(_py)):
    os.environ["STRIP_RELAUNCHED"] = "1"
    sys.exit(subprocess.call([_py, os.path.abspath(__file__)] + sys.argv[1:]))
# -------------------------------------------------------------------------------
"""Main program: reads every photo, finds the medicine + expiry, prints VALID / EXPIRED.

   python run_all.py                 all photos in the sample folder
   python run_all.py photo.jpg       one photo
   python run_all.py --speak         also speak the result (needs internet + gTTS)
   python run_all.py --lang kn       voice language: en (default), hi, kn
"""
import os
import sys
import csv

from expiry import find_expiry, is_expired
from medname import find_medicine
from ocr_test import find_photos, ocr_attempts

HERE = os.path.dirname(os.path.abspath(__file__))


def sentence(name, expiry, lang):
    n = name
    if not expiry:
        return {"en": f"{n or 'Medicine'}. I could not read the expiry date.",
                "hi": f"{n or 'दवा'}. एक्सपायरी तारीख पढ़ नहीं पाया।",
                "kn": f"{n or 'ಔಷಧಿ'}. ಅವಧಿ ದಿನಾಂಕ ಓದಲು ಆಗಲಿಲ್ಲ."}[lang]
    month, year, _ = expiry
    if is_expired(month, year):
        return {"en": f"{n or 'This medicine'}. This medicine has expired. Do not use it.",
                "hi": f"{n or 'यह दवा'}. यह दवा एक्सपायर हो चुकी है। इसे इस्तेमाल न करें।",
                "kn": f"{n or 'ಈ ಔಷಧಿ'}. ಈ ಔಷಧಿಯ ಅವಧಿ ಮುಗಿದಿದೆ. ಇದನ್ನು ಬಳಸಬೇಡಿ."}[lang]
    return {"en": f"{n or 'This medicine'}. Valid until month {month}, {year}.",
            "hi": f"{n or 'यह दवा'}. {year} के {month} महीने तक ठीक है।",
            "kn": f"{n or 'ಈ ಔಷಧಿ'}. {year} ರ {month} ತಿಂಗಳವರೆಗೆ ಬಳಸಬಹುದು."}[lang]


def speak(message, lang):
    try:
        from gtts import gTTS
        out = os.path.join(HERE, "last_result.mp3")
        gTTS(message, lang=lang).save(out)
        if os.name == "nt":
            os.startfile(out)
    except Exception as e:
        print("   (voice failed - needs internet and gTTS):", e)


def main():
    args = sys.argv[1:]
    talk = "--speak" in args
    lang = "en"
    if "--lang" in args:
        lang = args[args.index("--lang") + 1]
        if lang not in ("en", "hi", "kn"):
            sys.exit("--lang must be en, hi or kn")
    files = [a for a in args if not a.startswith("--") and a != lang] or find_photos()

    if not files:
        print("No photos found yet. Put strip photos in the 'sample' folder and run again.")
        return

    rows = []
    for path in files:
        name = expiry = None
        text = ""
        for text in ocr_attempts(path):                    # stop early when both are found
            name, expiry = find_medicine(text), find_expiry(text)
            if name and expiry and expiry[2] == "keyword":
                break
        print("\n" + os.path.basename(path))
        print("   Medicine :", f"{name[0]} (match {name[1]}%)" if name else "NOT FOUND")
        if expiry:
            month, year, how = expiry
            status = "EXPIRED" if is_expired(month, year) else "VALID"
            print(f"   Expiry   : {month:02d}/{year} -> {status}" + ("  (guessed)" if how == "guessed" else ""))
        else:
            status = "NOT FOUND"
            print("   Expiry   : NOT FOUND")
            print("   OCR text :", text.strip()[:300])
        if talk:
            speak(sentence(name[0] if name else None, expiry, lang), lang)
        rows.append([os.path.basename(path), name[0] if name else "",
                     f"{expiry[0]:02d}/{expiry[1]}" if expiry else "", status])

    out = os.path.join(HERE, "results.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "medicine", "expiry", "status"])
        w.writerows(rows)
    print("\nSaved summary to", out)


if __name__ == "__main__":
    main()
