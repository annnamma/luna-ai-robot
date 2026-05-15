"""
speaker.py

Mock speaker / Piper structure.
"""

from typing import List


class Speaker:
    def __init__(self):
        self.spoken_log: List[str] = []
        self.initialized = False

    def initialize(self) -> None:
        self.initialized = True

    def speak(self, text: str) -> None:
        self.spoken_log.append(text)

    def last_utterance(self) -> str:
        if not self.spoken_log:
            return ""
        return self.spoken_log[-1]
