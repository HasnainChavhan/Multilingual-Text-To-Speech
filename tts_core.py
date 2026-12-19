"""Config and bounded audio collection for Kira text-to-speech."""
from collections.abc import AsyncIterable

MAX_TEXT = 2000
MAX_AUDIO_BYTES = 8 * 1024 * 1024
VOICES = {
    "Marathi": {"Male": "mr-IN-ManoharNeural", "Female": "mr-IN-AarohiNeural"},
    "Hindi": {"Male": "hi-IN-MadhurNeural", "Female": "hi-IN-SwaraNeural"},
    "Bengali": {"Male": "bn-IN-PrabirNeural", "Female": "bn-IN-TanishaaNeural"},
    "Tamil": {"Male": "ta-IN-ValluvarNeural", "Female": "ta-IN-PallaviNeural"},
}

def validate(text: str, language: str, voice_type: str) -> tuple[str, str]:
    text = text.strip()
    if not text or len(text) > MAX_TEXT:
        raise ValueError(f"Enter 1-{MAX_TEXT} characters.")
    try:
        voice = VOICES[language][voice_type]
    except KeyError as exc:
        raise ValueError("Choose a supported language and voice.") from exc
    return text, voice

async def collect_audio(chunks: AsyncIterable[dict], max_bytes: int = MAX_AUDIO_BYTES) -> bytes:
    audio = bytearray()
    async for chunk in chunks:
        if chunk.get("type") == "audio":
            data = chunk.get("data", b"")
            if len(audio) + len(data) > max_bytes:
                raise ValueError("Generated audio exceeds the permitted size.")
            audio.extend(data)
    if not audio:
        raise RuntimeError("Speech service returned no audio.")
    return bytes(audio)
