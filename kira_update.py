"""Streamlit speech workspace with bounded generation and in-session playback."""
import asyncio
import edge_tts
import streamlit as st
from tts_core import MAX_TEXT, VOICES, collect_audio, validate

st.set_page_config(page_title="Kira | Multilingual TTS", page_icon="🎙️", layout="wide")
st.title("Kira | Multilingual speech studio")
st.write("Create natural-sounding neural speech in four Indian languages.")
st.caption("Marathi · Hindi · Bengali · Tamil")
EXAMPLES = {"Marathi": "नमस्कार, तुमचे स्वागत आहे.", "Hindi": "नमस्कार, आपका स्वागत है।",
            "Bengali": "নমস্কার, আপনাকে স্বাগত জানাই।", "Tamil": "வணக்கம், உங்களை வரவேற்கிறோம்."}


async def generate_audio(value: str, voice: str) -> bytes:
    async with asyncio.timeout(40):
        return await collect_audio(edge_tts.Communicate(value, voice).stream())


def use_example():
    st.session_state.speech_text = EXAMPLES[st.session_state.speech_language]


left, right = st.columns([1.2, 1], gap="large")
with left:
    with st.container(border=True):
        st.subheader("Script")
        language = st.selectbox("Language", list(VOICES), key="speech_language")
        st.button("Use sample phrase", on_click=use_example)
        text = st.text_area("Enter text", max_chars=MAX_TEXT, height=220, key="speech_text")
        voice_type = st.radio("Voice", ["Male", "Female"], horizontal=True)
        st.caption(f"{len(text):,} / {MAX_TEXT:,} characters")
        generate = st.button("Generate audio", type="primary", use_container_width=True)
    st.caption("Generating audio sends the text to an external speech service. Never enter confidential information.")

if generate:
    st.session_state.pop("audio", None)
    st.session_state.pop("audio_info", None)
    try:
        value, voice = validate(text, language, voice_type)
        with st.spinner("Generating speech…"):
            st.session_state.audio = asyncio.run(generate_audio(value, voice))
            st.session_state.audio_info = {"language": language, "voice": voice_type, "length": len(value)}
    except ValueError as exc:
        st.warning(str(exc))
    except (TimeoutError, RuntimeError):
        st.error("Speech generation did not complete. Please try again later.")
    except Exception:
        st.error("The speech service is unavailable. Please try again later.")

with right:
    st.subheader("Audio output")
    if "audio" in st.session_state:
        info = st.session_state.audio_info
        with st.container(border=True):
            st.success("Audio ready")
            a, b = st.columns(2)
            a.metric("Language", info["language"])
            b.metric("Size", f'{len(st.session_state.audio) / 1024:.1f} KB')
            st.caption(f'{info["voice"]} voice · {info["length"]:,} characters · MP3')
            st.audio(st.session_state.audio, format="audio/mp3")
            st.download_button("Download MP3", st.session_state.audio, "kira-speech.mp3",
                               mime="audio/mpeg", use_container_width=True)
            if st.button("Clear generated audio", use_container_width=True):
                st.session_state.pop("audio", None)
                st.session_state.pop("audio_info", None)
                st.rerun()
    else:
        with st.container(border=True):
            st.write("Your generated audio will appear here with playback and MP3 download controls.")
            st.caption("Choose a language, enter text or try a sample phrase, then generate.")
st.divider()
st.markdown("[Source repository](https://github.com/HasnainChavhan/Multilingual-Text-To-Speech) · [Engineering portfolio](https://hasnainchavhan.github.io/)")
