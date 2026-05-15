"""
face_tracking.py

Continuous face tracking logic for Luna.

Features:
- choose and keep a target face
- compute tracking error relative to frame center
- head reacts first
- base follows more slowly
- deadband prevents jitter
- smoothing prevents sudden jumps
"""

from typing import List, Optional, Dict
from state.robot_state import Face


class FaceTracker:
    def __init__(
        self,
        frame_width: int = 640,
        frame_height: int = 480,
        deadband_px: int = 25,
        head_gain: float = 0.08,
        base_gain: float = 0.03,
        max_step_deg: float = 5.0,
        smoothing: float = 0.6,
        base_follow_threshold_px: int = 80,
    ):
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.deadband_px = deadband_px
        self.head_gain = head_gain
        self.base_gain = base_gain
        self.max_step_deg = max_step_deg
        self.smoothing = smoothing
        self.base_follow_threshold_px = base_follow_threshold_px

        self.current_target_id: Optional[int] = None
        self._last_head_delta = 0.0
        self._last_base_delta = 0.0

    def select_target(self, faces: List[Face]) -> Optional[Face]:
        if not faces:
            self.current_target_id = None
            return None

        if self.current_target_id is not None:
            for face in faces:
                if face.face_id == self.current_target_id:
                    return face

        image_cx = self.frame_width / 2
        image_cy = self.frame_height / 2

        best_face = min(
            faces,
            key=lambda f: abs(f.center_x - image_cx) + abs(f.center_y - image_cy),
        )
        self.current_target_id = best_face.face_id
        return best_face

    def compute_error(self, face: Face) -> Dict[str, float]:
        image_cx = self.frame_width / 2
        image_cy = self.frame_height / 2
        error_x = face.center_x - image_cx
        error_y = face.center_y - image_cy
        return {"error_x": error_x, "error_y": error_y}

    def compute_servo_adjustments(self, face: Face) -> Dict[str, float]:
        errors = self.compute_error(face)
        error_x = errors["error_x"]

        if abs(error_x) <= self.deadband_px:
            head_delta = 0.0
            base_delta = 0.0
        else:
            raw_head = -self._clamp(error_x * self.head_gain, -self.max_step_deg, self.max_step_deg)

            if abs(error_x) >= self.base_follow_threshold_px:
                raw_base = -self._clamp(error_x * self.base_gain, -self.max_step_deg, self.max_step_deg)
            else:
                raw_base = 0.0

            head_delta = self._smooth(raw_head, self._last_head_delta)
            base_delta = self._smooth(raw_base, self._last_base_delta)

        self._last_head_delta = head_delta
        self._last_base_delta = base_delta

        return {
            "head_yaw_delta": head_delta,
            "base_yaw_delta": base_delta,
            "error_x": error_x,
            "error_y": errors["error_y"],
        }

    def reset(self) -> None:
        self.current_target_id = None
        self._last_head_delta = 0.0
        self._last_base_delta = 0.0

    def _smooth(self, current: float, previous: float) -> float:
        return (self.smoothing * previous) + ((1.0 - self.smoothing) * current)

    @staticmethod
    def _clamp(value: float, low: float, high: float) -> float:
        return max(low, min(high, value))