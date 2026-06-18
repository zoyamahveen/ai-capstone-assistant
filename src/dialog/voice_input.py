"""
dialog/voice_input.py
======================
Optional speech-to-text front-end for the "accept voice/text command" part
of the brief.

This wraps ``SpeechRecognition`` + ``PyAudio`` so the rest of the pipeline
never has to care whether the user is typing or talking -- both paths
produce the same thing: a plain string handed to ``DialogEngine.parse()``.

The module is intentionally optional. Voice libraries pull in system audio
dependencies that aren't appropriate to force on everyone who just wants
the text/vision parts of this capstone, so they live in
``requirements-optional.txt`` instead of ``requirements.txt``. Callers
should check :func:`is_available` and fall back to text input (as
``cli.py`` does) if it returns ``False``.

Note: ``recognize_google`` below uses the free Google Web Speech API
through the SpeechRecognition library, which requires an internet
connection. For a fully offline alternative, swap this function's body for
a local engine such as Vosk -- the rest of the pipeline doesn't care how
``listen()`` produces its text.
"""
from __future__ import annotations

try:
    import speech_recognition as sr

    _SR_AVAILABLE = True
except ImportError:  # pragma: no cover - exercised only when optional deps installed
    _SR_AVAILABLE = False


def is_available() -> bool:
    return _SR_AVAILABLE


def listen(timeout: int = 5) -> str:
    """Capture one spoken command from the default microphone.

    Raises ``RuntimeError`` if voice input isn't installed, or whatever
    exception SpeechRecognition raises if nothing intelligible was heard
    (callers in this project catch that and fall back to typed input).
    """
    if not _SR_AVAILABLE:
        raise RuntimeError(
            "Voice input requires 'SpeechRecognition' and 'PyAudio'. "
            "Install with: pip install -r requirements-optional.txt"
        )
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source, timeout=timeout)
    return recognizer.recognize_google(audio)
