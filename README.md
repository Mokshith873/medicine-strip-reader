# 💊 Medicine Strip Reader

A web app that helps elderly people check medicine strips. Point a camera at a strip, and the app reads the **medicine name** and **expiry date**, says whether it is **valid or expired**, speaks the result aloud in **English, Hindi or Kannada**, and sets **daily dose reminders**.

> It only reads the printed label. It does not give medical advice.

## Why this project

Many older people cannot read the tiny print on medicine strips. They may take an expired tablet or confuse two medicines. This app turns the label into large text and spoken words in a local language.

## Features

- Reads text from a strip photo (camera or upload) using OCR
- Finds the expiry date in messy text, including formats like `EXP 03/2027`, `Exp: MAR 2027`, `E.D. 05/27` and `EXP0327`
- Fixes common OCR mistakes (`O` read as `0`, `l` read as `1`)
- Matches the medicine name against a list, even with spelling errors (`METFORM1N` becomes Metformin)
- Shows a green **VALID** or red **EXPIRED** result
- Speaks the result in English, Hindi or Kannada
- Saves medicines with daily reminder times and shows doses that are due
- Elder mode with large text

## How it works

```
Photo -> OCR (EasyOCR) -> text -> expiry finder (regex) -> VALID / EXPIRED
                              \-> name matcher (fuzzy match) -> medicine name
                                         |
                           voice (gTTS)  +  reminders (SQLite)
```

If the first OCR attempt misses something, the app retries with a contrast-enhanced image and rotated versions.

## Tech stack

Python, OpenCV, EasyOCR, RapidFuzz, gTTS, SQLite, Streamlit

## Setup

Use **Python 3.11** (EasyOCR does not install on the newest Python versions yet).

```bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

Command line version (reads every photo in a `sample/` folder):

```bash
python run_all.py
python run_all.py --speak --lang kn
```

## Tests

```bash
python test_expire.py      # expiry date finder
python test_medname.py     # medicine name matcher
```

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit web app |
| `expiry.py` | Finds the expiry date and checks if it has passed |
| `medname.py` | Fuzzy-matches the medicine name using `medicines.csv` |
| `medicines.csv` | List of known medicine names (add more here) |
| `ocr_test.py` | OCR with retries (contrast, colour, rotation) |
| `speech.py` | Spoken sentences and voice in 3 languages |
| `reminders.py` | Saved medicines and dose reminders (SQLite) |
| `run_all.py` | Command line version |

## Limitations

- OCR struggles with shiny foil glare, curved strips and blur
- The name matcher only knows medicines listed in `medicines.csv`
- Voice needs an internet connection
- Reminders only show while the app is open in the browser
- Not a medical device

## Future work

- Phone notifications and a family alert for missed doses
- A trained text-region detector to improve OCR on foil strips
- Barcode scan as a backup when OCR fails
- Accuracy report on a larger set of real strip photos

## Author

Built by Tandle Mokshith.