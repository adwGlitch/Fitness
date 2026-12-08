"""Non-blocking background voice guidance for FormFit AI."""

import queue
import subprocess
import sys
import threading
import time


class VoiceCoach:
    """Rate-limited, non-blocking TTS coach using native OS speech with zero heavy deps."""

    def __init__(self, enabled=True):
        self.enabled = bool(enabled)
        self._queue = queue.Queue(maxsize=2)
        self._stop_event = threading.Event()
        self._last_spoken_text = ""
        self._last_spoken_time = 0.0
        self._min_interval = 3.5
        self._worker = threading.Thread(target=self._run_loop, daemon=True)
        self._worker.start()

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        if not self.enabled:
            self._clear_queue()

    def _clear_queue(self):
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
                self._queue.task_done()
            except queue.Empty:
                break

    def speak(self, text, force=False):
        """Queue short coaching cue without blocking the UI or pose thread."""
        if not self.enabled or not text:
            return
        now = time.monotonic()
        if not force:
            if (now - self._last_spoken_time) < self._min_interval:
                return
            if text == self._last_spoken_text and (now - self._last_spoken_time) < 10.0:
                return
        # Drop stale pending cue so only the freshest guidance plays
        if self._queue.full():
            try:
                self._queue.get_nowait()
                self._queue.task_done()
            except queue.Empty:
                pass
        try:
            self._queue.put_nowait(str(text))
            self._last_spoken_text = str(text)
            self._last_spoken_time = now
        except queue.Full:
            pass

    def _run_loop(self):
        while not self._stop_event.is_set():
            try:
                text = self._queue.get(timeout=0.4)
            except queue.Empty:
                continue
            try:
                self._speak_native(text)
            except Exception as e:
                print(f"VoiceCoach skipped cue: {e}")
            finally:
                self._queue.task_done()

    @staticmethod
    def _speak_native(text):
        safe_text = text.replace('"', "").replace("'", "").replace("\n", " ").strip()
        if not safe_text:
            return
        if sys.platform.startswith("win"):
            ps_script = (
                "Add-Type -AssemblyName System.Speech; "
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                "$s.Rate = 1; "
                f"$s.Speak('{safe_text}')"
            )
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=8,
                creationflags=creationflags,
                check=False,
            )
        elif sys.platform == "darwin":
            subprocess.run(["say", safe_text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8, check=False)
        else:
            subprocess.run(["spd-say", safe_text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8, check=False)

    def shutdown(self):
        self._stop_event.set()
        self._clear_queue()

