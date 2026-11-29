"""Medicine Strip Reader - web app (scan, expiry check, voice, daily reminders).

Run from the 'Only py' folder:
    ..\\venv\\Scripts\\python.exe -m streamlit run app.py
"""
import os
import tempfile
import streamlit as st

from expiry import find_expiry, is_expired
from medname import find_medicine
from speech import sentence, voice_bytes
import reminders

st.set_page_config(page_title="Medicine Strip Reader", page_icon="💊", layout="centered")

# ---------- sidebar ----------
elder = st.sidebar.checkbox("Elder mode (large text)", value=True)
lang_label = st.sidebar.selectbox("Voice language", ["English", "Hindi", "Kannada"])
LANG = {"English": "en", "Hindi": "hi", "Kannada": "kn"}[lang_label]

if elder:
    st.markdown("<style>html, body, p, label, li, button {font-size: 22px !important;}</style>",
                unsafe_allow_html=True)

st.title("💊 Medicine Strip Reader")
st.caption("Take a photo of a medicine strip. It reads the name and expiry date and tells you if it is safe to use.")


def analyse(text):
    return find_medicine(text), find_expiry(text)


tab_photo, tab_text, tab_rem = st.tabs(["📷 Photo", "⌨️ Type text (test)", "⏰ My medicines"])

# ---------- photo tab ----------
with tab_photo:
    cam = st.camera_input("Take a photo of the strip")
    up = st.file_uploader("...or upload a photo", type=["jpg", "jpeg", "png", "webp"])
    img = cam or up
    if img is not None and st.button("Read strip", type="primary"):
        from ocr_test import ocr_attempts            # loaded only when needed
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as f:
            f.write(img.getvalue())
            path = f.name
        text = ""
        with st.spinner("Reading the strip... the first time takes about a minute"):
            for text in ocr_attempts(path):
                name, expiry = analyse(text)
                if name and expiry and expiry[2] == "keyword":
                    break
        os.remove(path)
        st.session_state["text"] = text

# ---------- typed-text tab (works with no photos) ----------
with tab_text:
    typed = st.text_area("Paste or type text like OCR would read it",
                         "METFORM1N 500mg MFG 01/2025 EXP 03/2027")
    if st.button("Check text"):
        st.session_state["text"] = typed

# ---------- result (shown under the tabs) ----------
text = st.session_state.get("text")
if text is not None:
    name, expiry = analyse(text)
    st.divider()
    st.subheader("Result")
    st.write(f"**Medicine:** {name[0] if name else 'Not found'}")
    if expiry:
        month, year, how = expiry
        if is_expired(month, year):
            st.error(f"EXPIRED  ({month:02d}/{year}).  Do not use this medicine.")
        else:
            st.success(f"VALID until {month:02d}/{year}")
        if how == "guessed":
            st.caption("No 'EXP' word was found, so this date is a guess.")
    else:
        st.warning("Could not read the expiry date. Try a clearer photo with less glare.")

    if st.button("🔊 Speak result"):
        try:
            msg = sentence(name[0] if name else None, expiry, LANG)
            st.audio(voice_bytes(msg, LANG), format="audio/mp3")
        except Exception as e:
            st.error(f"Voice needs internet and gTTS installed: {e}")

    # save to the reminder list
    if name and not (expiry and is_expired(expiry[0], expiry[1])):
        st.write("**Set reminders for this medicine**")
        times_text = st.text_input("Times (24-hour, comma separated)", "08:00, 20:00")
        if st.button("Save to my medicines"):
            times = reminders.parse_times(times_text)
            if times is None:
                st.error("Use times like 08:00, 20:30")
            else:
                exp_text = f"{expiry[0]:02d}/{expiry[1]}" if expiry else ""
                reminders.add_med(name[0], exp_text, times)
                st.success(f"Saved {name[0]} at {', '.join(times)}. See the 'My medicines' tab.")
    elif name:
        st.info("Expired medicines are not added to reminders.")

    with st.expander("What the OCR read"):
        st.text(text)


# ---------- reminders tab ----------
@st.fragment(run_every=30)
def due_panel():
    """Rechecks every 30 seconds for doses that are due and not yet taken."""
    due = reminders.due_now()
    if not due:
        st.success("No doses waiting right now.")
        return
    st.warning("Time to take your medicine:")
    for med_id, name, t in due:
        c1, c2 = st.columns([3, 1])
        c1.write(f"**{name}**  (was due at {t})")
        if c2.button("Taken ✅", key=f"taken_{med_id}_{t}"):
            reminders.mark_taken(med_id, t)
            st.rerun(scope="fragment")


with tab_rem:
    st.subheader("Today's doses")
    due_panel()
    st.subheader("Saved medicines")
    meds = reminders.list_meds()
    if not meds:
        st.write("Nothing saved yet. Scan a strip and click 'Save to my medicines'.")
    for med_id, name, exp, times in meds:
        c1, c2 = st.columns([4, 1])
        label = f"**{name}**  at {', '.join(times)}"
        if exp:
            month, year = exp.split("/")
            label += f"  (expires {exp})"
            if is_expired(int(month), int(year)):
                label += "  🔴 EXPIRED"
        c1.write(label)
        if c2.button("Delete", key=f"del_{med_id}"):
            reminders.delete_med(med_id)
            st.rerun()
