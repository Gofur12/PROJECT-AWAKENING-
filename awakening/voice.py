"""Optional offline text-to-speech adapter; requires pyttsx3 installed separately."""
class VoiceOutput:
    def __init__(self) -> None:
        self._engine = None

    def speak(self, text: str) -> None:
        if self._engine is None:
            try:
                import pyttsx3
                self._engine = pyttsx3.init()
            except Exception as exc:
                raise RuntimeError("Voice output belum tersedia. Instal opsional: pip install pyttsx3. " + str(exc)) from exc
        self._engine.say(text)
        self._engine.runAndWait()
