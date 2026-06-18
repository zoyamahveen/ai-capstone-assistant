"""
dialog/voice_output.py
========================
Optional offline text-to-speech using ``pyttsx3``, which drives the
operating system's built-in speech engine -- no internet connection or API
key required. Mirrors the availability pattern in ``voice_input.py`` so
the CLI/GUI can check once and decide whether to speak responses aloud.
"""
from __future__ import annotations

try:
    import pyttsx3

    _TTS_AVAILABLE = True
except ImportError:  # pragma: no cover - exercised only when optional deps installed
    _TTS_AVAILABLE = False


def is_available() -> bool:
    return _TTS_AVAILABLE


def speak(text: str) -> None:
    """Speak ``text`` aloud. Silently does nothing if pyttsx3 isn't installed,
    since the CLI/GUI already print the text either way."""
    if not _TTS_AVAILABLE:
        return
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
