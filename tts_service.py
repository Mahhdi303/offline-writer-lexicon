"""Offline Windows SAPI5 Text-to-Speech worker supporting English and French voices."""

from __future__ import annotations

import queue
import threading


class TTSService:
    """Non-blocking background speech synthesizer for offline pronunciation."""

    def __init__(self) -> None:
        self._queue: queue.Queue[tuple[str, str] | None] = queue.Queue()
        self._voices: dict[str, str] = {}
        self._thread = threading.Thread(target=self._worker, name="TTSWorker", daemon=True)
        self._thread.start()

    def _init_engine(self):
        import pyttsx3

        engine = pyttsx3.init("sapi5")
        engine.setProperty("rate", 165)
        try:
            voices = engine.getProperty("voices") or []
            for voice in voices:
                vid = (getattr(voice, "id", "") or "").lower()
                vname = (getattr(voice, "name", "") or "").lower()
                langs = [str(x).lower() for x in (getattr(voice, "languages", []) or [])]

                if "en" not in self._voices and (
                    "en-us" in vid
                    or "en_us" in vid
                    or "en-gb" in vid
                    or "david" in vname
                    or "zira" in vname
                    or any("en" in l for l in langs)
                ):
                    self._voices["en"] = voice.id

                if "fr" not in self._voices and (
                    "fr-fr" in vid
                    or "fr_fr" in vid
                    or "fr-ca" in vid
                    or "hortense" in vname
                    or "paul" in vname
                    or "julie" in vname
                    or "claude" in vname
                    or any("fr" in l for l in langs)
                ):
                    self._voices["fr"] = voice.id
        except Exception:
            pass
        return engine

    def _worker(self) -> None:
        engine = None
        while True:
            item = self._queue.get()
            if item is None:
                break
            text, lang = item
            try:
                if engine is None:
                    engine = self._init_engine()
                voice_id = self._voices.get(lang) or self._voices.get("en")
                if voice_id:
                    engine.setProperty("voice", voice_id)
                engine.say(text)
                engine.runAndWait()
            except Exception:
                engine = None

    def speak(self, text: str, lang: str = "en") -> None:
        """Queue text to be spoken aloud immediately in `lang` ('en'|'fr')."""
        cleaned = (text or "").strip()
        if not cleaned:
            return
        while not self._queue.empty():
            try:
                item = self._queue.get_nowait()
                if item is None:
                    self._queue.put(None)
                    return
            except queue.Empty:
                break
        self._queue.put((cleaned, lang if lang in ("en", "fr") else "en"))

    def shutdown(self) -> None:
        """Cleanly stop the background TTS worker."""
        try:
            self._queue.put(None)
        except Exception:
            pass
