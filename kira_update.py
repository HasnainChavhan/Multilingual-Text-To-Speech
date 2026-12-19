import asyncio
import edge_tts
import streamlit as st
from tts_core import MAX_TEXT, VOICES, collect_audio, validate

st.set_page_config(page_title="Kira | Multilingual TTS", layout="centered")
st.title("Kira · Multilingual Text-to-Speech")
st.caption("Generate and download neural MP3 speech in Marathi, Hindi, Bengali and Tamil.")
st.info("Text is sent to the external speech provider when you select Generate. Do not enter sensitive information.")
text = st.text_area("Enter text", max_chars=MAX_TEXT, height=180)
language = st.selectbox("Language", list(VOICES))
voice_type = st.radio("Voice", ["Male", "Female"], horizontal=True)

async def generate_audio(value: str, voice: str) -> bytes:
    async with asyncio.timeout(40):
        return await collect_audio(edge_tts.Communicate(value, voice).stream())

if st.button("Generate audio", type="primary"):
    st.session_state.pop("audio", None)
    try:
        value, voice = validate(text, language, voice_type)
        with st.spinner("Generating speech…"):
            st.session_state.audio = asyncio.run(generate_audio(value, voice))
    except ValueError as exc:
        st.warning(str(exc))
    except (TimeoutError, RuntimeError):
        st.error("Speech generation did not complete. Please try again later.")
    except Exception:
        st.error("The speech service is unavailable. Please try again later.")

if "audio" in st.session_state:
    st.audio(st.session_state.audio, format="audio/mp3")
    st.download_button("Download MP3", st.session_state.audio, "kira-speech.mp3", mime="audio/mpeg")
    if st.button("Clear generated audio"):
        st.session_state.pop("audio", None)
        st.rerun()
