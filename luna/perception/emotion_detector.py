"""
emotion_detector.py

Mock emotion detector.
"""

from state.robot_state import EmotionSnapshot


class EmotionDetector:
    def __init__(self, model_path: str = ""):
        self.model_path = model_path

    def detect_emotion(self, frame, timestamp: float) -> EmotionSnapshot:
        emo = frame.metadata.get("emotion", {"label": "neutral", "confidence": 0.5})
        return EmotionSnapshot(
            label=emo.get("label", "neutral"),
            confidence=float(emo.get("confidence", 0.5)),
            timestamp=timestamp,
        )
