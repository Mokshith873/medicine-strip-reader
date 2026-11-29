"""Medicine Strip Reader - web app (scan, expiry check, voice, daily reminders).

Run from the 'Only py' folder:
    ..\\venv\\Scripts\\python.exe -m streamlit run app.py
"""
import os
import html
import tempfile
import streamlit as st

from expiry import find_expiry, is_expired
from medname import find_medicine
from speech import sentence, voice_bytes
import reminders

st.set_page_config(page_title="Medicine Strip Reader", page_icon="💊", layout="centered")

# ---------------------------------------------------------------- sidebar
st.sidebar.header("Settings")
elder = st.sidebar.toggle("Elder mode (large text)", value=True)
lang_label = st.sidebar.selectbox("Voice language", ["English", "Hindi", "Kannada"])
LANG = {"English": "en", "Hindi": "hi", "Kannada": "kn"}[lang_label]
st.sidebar.caption("This app only reads the printed label. It does not give medical advice.")

# ---------------------------------------------------------------- style
CSS = """
<style>
#MainMenu, footer {visibility: hidden;}
html {font-size: __BASE__px;}
.block-container {padding-top: 2rem; max-width: 760px;}
.hero {text-align: center; padding: .5rem 0 .25rem;}
.hero h1 {font-size: 2.3rem; margin: 0 0 .2rem; padding: 0;}
.hero p {opacity: .75; margin: 0;}
.steps {display: flex; gap: 12px; margin: 1.1rem 0 1.4rem;}
.step {flex: 1; border: 1px solid rgba(128,128,128,.35); border-radius: 14px;
       padding: 12px 8px; text-align: center; line-height: 1.3;}
.step .ic {display: block; font-size: 1.7rem;}
.card {border-radius: 18px; padding: 20px 24px; margin: 14px 0 10px; border: 2px solid;}
.card.valid   {background: rgba(34,197,94,.14);  border-color: rgba(34,197,94,.75);}
.card.expired {background: rgba(239,68,68,.14);  border-color: rgba(239,68,68,.80);}
.card.unknown {background: rgba(245,158,11,.14); border-color: rgba(245,158,11,.80);}
.card .tag  {font-weight: 800; letter-spacing: .06em; font-size: .95rem;}
.card .med  {font-size: 2rem; font-weight: 800; margin: .25rem 0 .1rem;}
.card .date {font-size: 1.15rem; opacity: .9;}
.card .note {font-size: .9rem; opacity: .7; margin-top: .4rem;}
.pill {display: inline-block; padding: 2px 12px; border-radius: 999px; margin: 2px 6px 2px 0;
       background: rgba(99,102,241,.20); font-weight: 600; font-size: .95rem;}
.badge-exp {color: #ef4444; font-weight: 700;}
.stButton > button {border-radius: 12px; font-weight: 700; padding: .55rem 1rem;}
.stTabs [data-baseweb="tab"] {font-size: 1.05rem; font-weight: 600;}
</style>
"""
st.markdown(CSS.replace("__BASE__", "20" if elder else "16"), unsafe_allow_html=True)

# ---------------------------------------------------------------- header
st.markdown(
    "<div class='hero'><h1>💊 Medicine Strip Reader</h1>"
    "<p>Check the medicine name and expiry date in seconds</p></div>"
    "<div class='steps'>"
    "<div class='step'><span class='ic'>📷</span>1. Scan the strip</div>"
    "<div class='step'><span class='ic'>🔍</span>2. See the result</div>"
    "<div class='step'><span class='ic'>🔊</span>3. Listen to it</div>"
    "</div>",
    unsafe_allow_html=True,
)


def analyse(text):
    return find_medicine(text), find_expiry(text)


def pills(times):
    return "".join(f"<span class='pill'>⏰ {html.escape(t)}</span>" for t in times)


tab_photo, tab_text, tab_rem = st.tabs(["📷 Scan", "⌨️ Type text", "⏰ My medicines"])

# ---------------------------------------------------------------- scan tab
with tab_photo:
    mode = st.radio("How do you want to add the photo?", ["Upload a photo", "Use the camera"],
                    horizontal=True)
    if mode == "Use the camera":
        img = st.camera_input("Hold the strip close and take a photo")
    else:
        img = st.file_uploader("Choose a photo of the strip", type=["jpg", "jpeg", "png", "webp"])
    if img is not None:
        st.image(img, caption="Your photo", use_container_width=True)

    with st.expander("Tips for a good photo"):
        st.markdown("- Use bright, even light\n- Avoid shiny glare on the foil\n"
                    "- Hold the camera straight above the strip\n- Make sure the name and EXP date are in the photo")

    if img is not None and st.button("🔍 Read strip", type="primary", use_container_width=True):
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

# ---------------------------------------------------------------- typed-text tab
with tab_text:
    st.caption("Useful for testing without a photo. Type or paste text like the OCR would read it.")
    typed = st.text_area("Text from the strip", "METFORM1N 500mg MFG 01/2025 EXP 03/2027")
    if st.button("Check text", use_container_width=True):
        st.session_state["text"] = typed

# ---------------------------------------------------------------- result
text = st.session_state.get("text")
if text is not None:
    name, expiry = analyse(text)
    med = html.escape(name[0]) if name else "Medicine not recognised"
    if expiry:
        month, year, how = expiry
        if is_expired(month, year):
            kind, tag = "expired", "⛔ EXPIRED - DO NOT USE"
        else:
            kind, tag = "valid", "✅ VALID - SAFE TO USE"
        date_line = f"Expiry: {month:02d}/{year}"
        note = "No 'EXP' word was found, so this date is a guess." if how == "guessed" else ""
    else:
        kind, tag, date_line = "unknown", "⚠️ COULD NOT READ THE EXPIRY DATE", "Try a clearer photo with less glare"
        note = ""
    st.markdown(
        f"<div class='card {kind}'><div class='tag'>{tag}</div><div class='med'>{med}</div>"
        f"<div class='date'>{date_line}</div>"
        + (f"<div class='note'>{note}</div>" if note else "") + "</div>",
        unsafe_allow_html=True,
    )

    if st.button("🔊 Speak the result", use_container_width=True):
        try:
            msg = sentence(name[0] if name else None, expiry, LANG)
            st.audio(voice_bytes(msg, LANG), format="audio/mp3", autoplay=True)
        except Exception as e:
            st.error(f"Voice needs internet and gTTS installed: {e}")

    if name and not (expiry and is_expired(expiry[0], expiry[1])):
        with st.expander("⏰ Set daily reminders for this medicine"):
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


# ---------------------------------------------------------------- reminders tab
@st.fragment(run_every=30)
def due_panel():
    """Rechecks every 30 seconds for doses that are due and not yet taken."""
    due = reminders.due_now()
    if not due:
        st.success("No doses waiting right now.")
        return
    st.warning("⏰ Time to take your medicine:")
    for med_id, name, t in due:
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**{name}**  \nwas due at {t}")
            if c2.button("Taken ✅", key=f"taken_{med_id}_{t}", use_container_width=True):
                reminders.mark_taken(med_id, t)
                st.rerun(scope="fragment")


with tab_rem:
    st.subheader("Today's doses")
    due_panel()
    st.subheader("Saved medicines")
    meds = reminders.list_meds()
    if not meds:
        st.write("Nothing saved yet. Scan a strip, then open 'Set daily reminders'.")
    for med_id, name, exp, times in meds:
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            extra = ""
            if exp:
                m, y = exp.split("/")
                extra = f"Expires {exp}"
                if is_expired(int(m), int(y)):
                    extra += "  <span class='badge-exp'>EXPIRED</span>"
            c1.markdown(f"**{html.escape(name)}**  \n{extra}", unsafe_allow_html=True)
            c1.markdown(pills(times), unsafe_allow_html=True)
            if c2.button("Delete", key=f"del_{med_id}", use_container_width=True):
                reminders.delete_med(med_id)
                st.rerun()
