"""
speech_input.py

Mock speech input / Whisper pipeline structure.
"""

from typing import List, Optional


class SpeechInput:
    def __init__(self):
        self._scripted_inputs: List[str] = []
        self._listening = False

    def load_script(self, utterances: List[str]) -> None:
        self._scripted_inputs = list(utterances)

    def start_listening(self) -> None:
        self._listening = True

    def stop_listening(self) -> None:
        self._listening = False

    def transcribe_once(self) -> Optional[str]:
        if not self._listening:
            return None
        if not self._scripted_inputs:
            return None
        return self._scripted_inputs.pop(0)
