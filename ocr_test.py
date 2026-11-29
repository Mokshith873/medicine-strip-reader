# --- auto-use the project's venv, so the Run button works too -----------------
import os, sys, subprocess
_py = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "venv", "Scripts", "python.exe"))
if (os.path.exists(_py) and not os.environ.get("STRIP_RELAUNCHED")
        and os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(_py)):
    os.environ["STRIP_RELAUNCHED"] = "1"
    sys.exit(subprocess.call([_py, os.path.abspath(__file__)] + sys.argv[1:]))
# -------------------------------------------------------------------------------
"""Reads text from a photo with EasyOCR.
Run it alone to see the raw OCR text:   python ocr_test.py            (all photos)
                                        python ocr_test.py photo.jpg  (one photo)
"""
import os
import sys
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
_reader = None


def find_photos():
    """Looks in sample/ (next to this folder or inside it), samples/, photos/."""
    folders = [os.path.join(HERE, "..", "sample"), os.path.join(HERE, "sample"),
               os.path.join(HERE, "samples"), os.path.join(HERE, "photos")]
    files = []
    for folder in folders:
        for ext in ("jpg", "jpeg", "png", "webp"):
            files += glob.glob(os.path.join(folder, "*." + ext))
            files += glob.glob(os.path.join(folder, "*." + ext.upper()))
    return sorted({os.path.normpath(p) for p in files})


def ocr_attempts(path):
    """Yields the OCR text so far after each try (contrast, colour, rotated x2).
    The caller can stop as soon as it has what it needs."""
    global _reader
    import cv2
    import easyocr

    if _reader is None:
        print("Loading OCR model (first time downloads ~100 MB, please wait)...")
        _reader = easyocr.Reader(["en"], gpu=False, verbose=False)

    img = cv2.imread(path)
    if img is None:
        return
    scale = 1600 / max(img.shape[:2])
    img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    contrast = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(gray)

    tries = [contrast, img,
             cv2.rotate(contrast, cv2.ROTATE_90_CLOCKWISE),
             cv2.rotate(contrast, cv2.ROTATE_90_COUNTERCLOCKWISE)]
    text = ""
    for t in tries:
        text += " " + " ".join(_reader.readtext(t, detail=0))
        yield text


if __name__ == "__main__":
    files = sys.argv[1:] or find_photos()
    if not files:
        print("No photos found. Put photos in the 'sample' folder and run again.")
    for p in files:
        last = ""
        for last in ocr_attempts(p):
            pass
        print(os.path.basename(p))
        print(repr(last.strip()))
        print()
