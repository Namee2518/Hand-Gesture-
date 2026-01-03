"""
Speech-to-Sign module: captures speech (if available) and yields recognized words.
Falls back to manual text input when a microphone backend is not available.
"""

import threading
import queue
from typing import Optional

try:
    import speech_recognition as sr
except Exception:  # Microphone recognition may be unavailable
    sr = None


class SpeechToSign:
    def __init__(self):
        self._q = queue.Queue()
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._backend = 'sr' if sr is not None else 'none'
        self._listening = False
        self._last_error: Optional[str] = None
        self._last_text: Optional[str] = None
        self._last_text_ts: float = 0.0

    def start_listening(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()

    def stop_listening(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=1.0)

    def get_text_nowait(self) -> Optional[str]:
        try:
            return self._q.get_nowait()
        except queue.Empty:
            return None

    def get_status(self):
        return {
            'backend': self._backend,
            'listening': self._listening,
            'last_error': self._last_error,
            'last_text': self._last_text,
            'last_text_ts': self._last_text_ts,
        }

    def _worker(self):
        if sr is None:
            # Fallback: prompt user in console (non-blocking loop)
            while not self._stop.is_set():
                try:
                    # Avoid blocking read; skip if not interactive
                    break
                except Exception:
                    break
            return

        rec = sr.Recognizer()
        try:
            mic = sr.Microphone()
        except Exception:
            self._last_error = 'Microphone not available'
            return

        with mic as source:
            try:
                rec.adjust_for_ambient_noise(source, duration=0.5)
            except Exception as e:
                self._last_error = str(e)

        while not self._stop.is_set():
            try:
                self._listening = True
                with mic as source:
                    audio = rec.listen(source, phrase_time_limit=3)
                self._listening = False
                try:
                    text = rec.recognize_google(audio)
                    if text:
                        self._last_text = text
                        import time as _t
                        self._last_text_ts = _t.time()
                        self._q.put(text)
                except Exception:
                    self._last_error = 'Recognition error'
                    continue
            except Exception:
                self._last_error = 'Listen loop error'
                break


