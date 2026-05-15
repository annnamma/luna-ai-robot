"""
emotion_detector.py

Emotion detector for Luna using:
facial_expression_recognition_mobilefacenet_2022july_int8.onnx

Model notes:
- input size: 112x112
- classes: angry, disgust, fearful, happy, neutral, sad, surprised
"""

from collections import Counter, deque
from typing import List, Optional

import cv2
import numpy as np

from luna.state.robot_state import EmotionSnapshot


class EmotionDetector:
    LABELS: List[str] = [
        "angry",
        "disgust",
        "fearful",
        "happy",
        "neutral",
        "sad",
        "surprised",
    ]

    def __init__(
        self,
        model_path: str,
        buffer_size: int = 7,
        min_confidence: float = 0.45,
    ):
        self.model_path = model_path
        self.min_confidence = min_confidence
        self.history = deque(maxlen=buffer_size)

        self.net = cv2.dnn.readNetFromONNX(model_path)

    def detect_emotion(self, frame, timestamp: float, face=None) -> EmotionSnapshot:
        """
        Returns a smoothed EmotionSnapshot for the current frame.

        Parameters:
        - frame: expected to have .image
        - timestamp: float
        - face: optional Face object with center_x, center_y, width, height
        """
        if frame is None or frame.image is None:
            return EmotionSnapshot(label="neutral", confidence=0.0, timestamp=timestamp)

        image = frame.image
        crop = self._extract_face_crop(image, face)

        if crop is None or crop.size == 0:
            return EmotionSnapshot(label="neutral", confidence=0.0, timestamp=timestamp)

        label, confidence, probabilities = self.predict_raw(crop)

        if confidence >= self.min_confidence:
            self.history.append(label)

        if len(self.history) == 0:
            stable_label = "neutral"
        else:
            stable_label = Counter(self.history).most_common(1)[0][0]

        return EmotionSnapshot(
            label=stable_label,
            confidence=float(confidence),
            timestamp=timestamp,
        )

    def predict_raw(self, face_bgr: np.ndarray):
        """
        Returns:
        - raw label
        - confidence
        - full probability array
        """
        blob = self._preprocess(face_bgr)
        self.net.setInput(blob)
        output = self.net.forward()

        scores = output[0]
        probabilities = self._softmax(scores)

        pred_idx = int(np.argmax(probabilities))
        confidence = float(probabilities[pred_idx])
        label = self.LABELS[pred_idx] if pred_idx < len(self.LABELS) else "neutral"

        return label, confidence, probabilities

    def predict_stable(self, face_bgr: np.ndarray):
        """
        Convenience method for older code paths.
        """
        label, confidence, probabilities = self.predict_raw(face_bgr)

        if confidence >= self.min_confidence:
            self.history.append(label)

        if len(self.history) == 0:
            stable_label = "neutral"
        else:
            stable_label = Counter(self.history).most_common(1)[0][0]

        return {
            "raw_emotion": label,
            "stable_emotion": stable_label,
            "confidence": confidence,
            "scores": probabilities,
        }

    def _extract_face_crop(self, image: np.ndarray, face) -> Optional[np.ndarray]:
        if face is None:
            return image

        x1 = max(0, int(face.center_x - face.width / 2))
        y1 = max(0, int(face.center_y - face.height / 2))
        x2 = min(image.shape[1], int(face.center_x + face.width / 2))
        y2 = min(image.shape[0], int(face.center_y + face.height / 2))

        if x2 <= x1 or y2 <= y1:
            return None

        return image[y1:y2, x1:x2]

    def _preprocess(self, face_bgr: np.ndarray) -> np.ndarray:
        """
        Preprocess for facial_expression_recognition_mobilefacenet_2022july_int8.onnx
        """
        resized = cv2.resize(face_bgr, (112, 112))
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        img = rgb.astype(np.float32) / 255.0

        # Simple normalized tensor
        # Shape: HWC -> CHW -> NCHW
        blob = np.transpose(img, (2, 0, 1))
        blob = np.expand_dims(blob, axis=0)

        return blob

    @staticmethod
    def _softmax(x: np.ndarray) -> np.ndarray:
        x = x - np.max(x)
        exp_x = np.exp(x)
        return exp_x / np.sum(exp_x)