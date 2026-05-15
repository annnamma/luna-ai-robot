"""
lcd_display.py

Mock LCD display.
"""

from typing import List, Dict, Any


class LCDDisplay:
    def __init__(self):
        self.initialized = False
        self.history: List[Dict[str, Any]] = []
        self.current_face = "neutral"
        self.current_text = ""

    def initialize(self) -> None:
        self.initialized = True
        self.history.append({"type": "init"})

    def show_face(self, emotion: str, tracking_locked: bool = False) -> None:
        self.current_face = emotion
        self.history.append(
            {
                "type": "face",
                "emotion": emotion,
                "tracking_locked": tracking_locked,
            }
        )

    def show_text(self, text: str) -> None:
        self.current_text = text
        self.history.append({"type": "text", "text": text})

    def clear(self) -> None:
        self.current_text = ""
        self.history.append({"type": "clear"})
