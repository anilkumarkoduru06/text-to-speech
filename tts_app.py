import os
import re
import uuid
from contextlib import contextmanager

import comtypes
from gtts import gTTS

VOICE_FILTER = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F]")
MAX_TEXT_LENGTH = 3000
FALLBACK_VOICES = [
    {"id": "en|com", "name": "English (US)", "gender": "n/a", "language": "en-US"},
    {"id": "en|co.uk", "name": "English (UK)", "gender": "n/a", "language": "en-UK"},
    {"id": "en|com.au", "name": "English (AU)", "gender": "n/a", "language": "en-AU"},
]


@contextmanager
def _com_init():
    initialized = False
    try:
        comtypes.CoInitialize()
        initialized = True
    except OSError:
        pass
    try:
        yield
    finally:
        if initialized:
            try:
                comtypes.CoUninitialize()
            except OSError:
                pass


def get_available_voices():
    # Avoid calling pyttsx3 at page load on Windows, because COM initialization
    # can fail in the Flask request thread. Use fallback voice options instead.
    return FALLBACK_VOICES


def _parse_fallback_voice(voice_id: str):
    parts = voice_id.split("|")
    if len(parts) == 2:
        return parts[0], parts[1]
    return "en", "com"


def validate_text(text: str) -> str:
    if not isinstance(text, str):
        raise ValueError("Text must be a string.")

    stripped = text.strip()
    if not stripped:
        raise ValueError("Text cannot be empty.")

    if len(stripped) > MAX_TEXT_LENGTH:
        raise ValueError(f"Text must be at most {MAX_TEXT_LENGTH} characters.")

    cleaned = VOICE_FILTER.sub("", stripped)
    if not cleaned:
        raise ValueError("Text contains no valid characters after cleaning.")

    return cleaned


def generate_speech(text: str, voice_id: str, rate: int, volume: float, output_folder: str) -> str:
    validated_text = validate_text(text)
    voice_id = voice_id or "en|com"
    rate = max(80, min(300, rate))
    volume = max(0.0, min(1.0, volume))

    os.makedirs(output_folder, exist_ok=True)

    if voice_id in {voice["id"] for voice in FALLBACK_VOICES}:
        filename = f"tts_{uuid.uuid4().hex}.mp3"
        output_path = os.path.join(output_folder, filename)
        lang, tld = _parse_fallback_voice(voice_id)
        tts = gTTS(text=validated_text, lang=lang, tld=tld)
        tts.save(output_path)
        return filename, "gTTS"

    try:
        import pyttsx3

        filename = f"tts_{uuid.uuid4().hex}.wav"
        output_path = os.path.join(output_folder, filename)

        with _com_init():
            engine = pyttsx3.init()
            if voice_id:
                engine.setProperty("voice", voice_id)
            engine.setProperty("rate", rate)
            engine.setProperty("volume", volume)
            engine.save_to_file(validated_text, output_path)
            engine.runAndWait()
            engine.stop()

        return filename, "pyttsx3"
    except Exception:
        filename = f"tts_{uuid.uuid4().hex}.mp3"
        output_path = os.path.join(output_folder, filename)
        lang, tld = _parse_fallback_voice(voice_id)
        tts = gTTS(text=validated_text, lang=lang, tld=tld)
        tts.save(output_path)
        return filename, "gTTS"
