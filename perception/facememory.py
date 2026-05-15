"""
facememory.py

Simple face memory for Luna.

Stores face images by person name.
Current version uses image saving so the pipeline works now.
Recognition can be improved later with embeddings.
"""

from pathlib import Path
from typing import Optional
import cv2
import time


class FaceMemory:
    def __init__(self, base_dir: str = "/home/luna/luna/memory/faces"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def add_face_crop(self, face_crop, name: str) -> bool:
        try:
            if face_crop is None or face_crop.size == 0:
                return False

            person_dir = self.base_dir / self._safe_name(name)
            person_dir.mkdir(parents=True, exist_ok=True)

            timestamp = int(time.time())
            out_path = person_dir / f"{timestamp}.jpg"

            ok = cv2.imwrite(str(out_path), face_crop)
            return bool(ok)
        except Exception as exc:
            print("Face save failed:", exc)
            return False

    def identify_face_crop(self, face_crop) -> Optional[str]:
        """
        Placeholder recognition:
        - returns the person's name if exactly one known person folder exists
        - otherwise returns None

        Replace later with real embedding-based recognition.
        """
        try:
            people = [p for p in self.base_dir.iterdir() if p.is_dir()]
            if len(people) == 1:
                return people[0].name
            return None
        except Exception as exc:
            print("Face identify failed:", exc)
            return None

    def list_known_people(self):
        return [p.name for p in self.base_dir.iterdir() if p.is_dir()]

    @staticmethod
    def _safe_name(name: str) -> str:
        cleaned = "".join(ch for ch in name.strip().lower() if ch.isalnum() or ch in ("_", "-"," "))
        return cleaned.replace(" ", "_")