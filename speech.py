"""Builds the spoken sentence (English / Hindi / Kannada) and makes the mp3 voice."""
import io
from expiry import is_expired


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


def voice_bytes(message, lang):
    """Returns mp3 bytes (needs internet + gTTS)."""
    from gtts import gTTS
    buf = io.BytesIO()
    gTTS(message, lang=lang).write_to_fp(buf)
    return buf.getvalue()
