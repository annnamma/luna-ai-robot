"""
servo_controller.py

Mock servo controller with smoother target-following behavior.

Later you can swap internals with PCA9685 writes while keeping:
- initialize()
- set_angle()
- get_angle()
- apply_tracking_adjustment()
- set_hands_pose()
- neutral_pose()
"""

from typing import Dict
from config.hardware import SERVO_LIMITS


class ServoController:
    def __init__(self):
        self.angles: Dict[str, float] = {
            "head_yaw": SERVO_LIMITS["head_yaw"].neutral_angle,
            "base_yaw": SERVO_LIMITS["base_yaw"].neutral_angle,
            "left_hand": SERVO_LIMITS["left_hand"].neutral_angle,
            "right_hand": SERVO_LIMITS["right_hand"].neutral_angle,
        }
        self.command_log = []

    def initialize(self) -> None:
        self.command_log.append(("initialize", dict(self.angles)))

    def set_angle(self, name: str, angle: float) -> None:
        limits = SERVO_LIMITS[name]
        clamped = max(limits.min_angle, min(limits.max_angle, angle))
        self.angles[name] = clamped
        self.command_log.append(("set_angle", name, clamped))

    def get_angle(self, name: str) -> float:
        return self.angles[name]

    def apply_tracking_adjustment(self, head_yaw_delta: float, base_yaw_delta: float) -> None:
        self.set_angle("head_yaw", self.angles["head_yaw"] + head_yaw_delta)
        self.set_angle("base_yaw", self.angles["base_yaw"] + base_yaw_delta)

    def set_hands_pose(self, left_hand: float, right_hand: float) -> None:
        self.set_angle("left_hand", left_hand)
        self.set_angle("right_hand", right_hand)

    def neutral_pose(self) -> None:
        for name, limits in SERVO_LIMITS.items():
            self.set_angle(name, limits.neutral_angle)

    def get_pose(self) -> Dict[str, float]:
        return dict(self.angles)