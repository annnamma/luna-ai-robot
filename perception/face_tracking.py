"""
face_tracking.py

Face tracking logic for Luna.

Responsibilities:
- select a target face
- return raw center position
- return smoothed center position
- compute servo adjustments
"""

from typing import List, Optional, Tuple, Dict
from luna.state.robot_state import Face


class FaceTracker:
    def __init__(
        self,
        frame_width: int = 640,
        frame_height: int = 480,
        deadband_px: int = 25,
        head_gain: float = 0.08,
        base_gain: float = 0.03,
        max_step_deg: float = 5.0,
        smoothing: float = 0.3,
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
        self.prev_x = frame_width // 2
        self.prev_y = frame_height // 2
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

    def get_position(self, faces: List[Face]) -> Optional[Tuple[int, int]]:
        target = self.select_target(faces)
        if target is None:
            return None
        return target.center_x, target.center_y

    def get_smooth_position(self, faces: List[Face]) -> Optional[Tuple[int, int]]:
        pos = self.get_position(faces)
        if pos is None:
            return None

        fx, fy = pos
        self.prev_x = int((1.0 - self.smoothing) * self.prev_x + self.smoothing * fx)
        self.prev_y = int((1.0 - self.smoothing) * self.prev_y + self.smoothing * fy)
        return self.prev_x, self.prev_y

    def compute_error_from_position(self, x: int, y: int) -> Dict[str, float]:
        image_cx = self.frame_width / 2
        image_cy = self.frame_height / 2
        return {
            "error_x": x - image_cx,
            "error_y": y - image_cy,
        }

    def compute_servo_adjustments(self, face: Face) -> Dict[str, float]:
        pos = self.get_smooth_position([face])
        if pos is None:
            return {
                "head_yaw_delta": 0.0,
                "base_yaw_delta": 0.0,
                "error_x": 0.0,
                "error_y": 0.0,
            }

        smooth_x, smooth_y = pos
        errors = self.compute_error_from_position(smooth_x, smooth_y)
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

            head_delta = self._smooth_delta(raw_head, self._last_head_delta)
            base_delta = self._smooth_delta(raw_base, self._last_base_delta)

        self._last_head_delta = head_delta
        self._last_base_delta = base_delta

        return {
            "head_yaw_delta": head_delta,
            "base_yaw_delta": base_delta,
            "error_x": errors["error_x"],
            "error_y": errors["error_y"],
            "smooth_x": smooth_x,
            "smooth_y": smooth_y,
        }

    def reset(self) -> None:
        self.current_target_id = None
        self.prev_x = self.frame_width // 2
        self.prev_y = self.frame_height // 2
        self._last_head_delta = 0.0
        self._last_base_delta = 0.0

    def _smooth_delta(self, current: float, previous: float) -> float:
        return 0.6 * previous + 0.4 * current

    @staticmethod
    def _clamp(value: float, low: float, high: float) -> float:
        return max(low, min(high, value))