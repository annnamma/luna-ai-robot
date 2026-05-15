"""
face_detection.py

Mock face detector.
"""

from typing import List
from state.robot_state import Face


class FaceDetector:
    def detect_faces(self, frame) -> List[Face]:
        faces_data = frame.metadata.get("faces", [])
        faces: List[Face] = []

        for idx, item in enumerate(faces_data):
            faces.append(
                Face(
                    face_id=item.get("face_id", idx),
                    center_x=item["center_x"],
                    center_y=item["center_y"],
                    width=item.get("width", 120),
                    height=item.get("height", 120),
                    confidence=item.get("confidence", 1.0),
                )
            )
        return faces
