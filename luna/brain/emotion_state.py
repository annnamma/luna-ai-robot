"""
emotion_state.py

Emotion smoothing and sampling logic.
"""

from collections import Counter
from typing import List, Optional
from state.robot_state import EmotionSnapshot


class EmotionState:
    def __init__(self, sample_window_size: int = 5, min_confidence: float = 0.5):
        self.sample_window_size = sample_window_size
        self.min_confidence = min_confidence
        self.samples: List[EmotionSnapshot] = []
        self.current_emotion: str = "neutral"

    def add_sample(self, snapshot: EmotionSnapshot) -> None:
        if snapshot.confidence < self.min_confidence:
            return

        self.samples.append(snapshot)
        if len(self.samples) > self.sample_window_size:
            self.samples.pop(0)

    def get_stable_emotion(self) -> str:
        if not self.samples:
            return self.current_emotion

        labels = [s.label for s in self.samples]
        winner = Counter(labels).most_common(1)[0][0]
        self.current_emotion = winner
        return self.current_emotion

    def refresh_if_ready(self) -> Optional[str]:
        if len(self.samples) < self.sample_window_size:
            return None
        return self.get_stable_emotion()

    def reset(self) -> None:
        self.samples.clear()
        self.current_emotion = "neutral"
