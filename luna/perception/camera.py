"""
camera.py

Mock camera implementation for software-only simulation.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class MockFrame:
    frame_id: int
    width: int
    height: int
    metadata: Dict[str, Any]


class Camera:
    def __init__(self, width: int = 640, height: int = 480, fps: int = 15):
        self.width = width
        self.height = height
        self.fps = fps
        self._opened = False
        self._frame_index = 0
        self._scripted_frames: List[Dict[str, Any]] = []

    def open(self) -> None:
        self._opened = True

    def close(self) -> None:
        self._opened = False

    def is_open(self) -> bool:
        return self._opened

    def load_script(self, scripted_frames: List[Dict[str, Any]]) -> None:
        self._scripted_frames = list(scripted_frames)

    def read(self) -> Optional[MockFrame]:
        if not self._opened:
            return None

        if self._frame_index < len(self._scripted_frames):
            meta = self._scripted_frames[self._frame_index]
        else:
            meta = {"faces": [], "emotion": {"label": "neutral", "confidence": 0.5}}

        frame = MockFrame(
            frame_id=self._frame_index,
            width=self.width,
            height=self.height,
            metadata=meta,
        )
        self._frame_index += 1
        return frame
