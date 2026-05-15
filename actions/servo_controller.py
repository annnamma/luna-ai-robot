"""
servo_controller.py

Pi-ready servo controller for PCA9685.

Features:
- config-based servo names, channels, limits, inversion
- mock fallback if hardware libraries are unavailable
- neutral pose support
- smooth servo motion
- simple face-tracking adjustment using face x-position
"""

from typing import Dict
import time

from luna.config.hardware import (
    SERVO_LIMITS,
    SERVO_CHANNELS,
    PCA9685_ADDRESS,
    PCA9685_FREQUENCY,
    TRACKING_CONFIG,
    SERVO_STEP,
)


class ServoController:
    def __init__(self):
        self.angles: Dict[str, float] = {
            name: limits.neutral_angle
            for name, limits in SERVO_LIMITS.items()
        }

        self.command_log = []
        self._backend = "mock"
        self._kit = None

    def initialize(self) -> None:
        try:
            from adafruit_servokit import ServoKit

            self._kit = ServoKit(
                channels=16,
                address=PCA9685_ADDRESS,
                frequency=PCA9685_FREQUENCY,
            )
            self._backend = "pca9685"
        except Exception:
            self._backend = "mock"

        self.command_log.append(("initialize", self._backend))
        time.sleep(0.5)   # small settling delay
        self.neutral_pose(smooth=True)

    def set_angle(self, name: str, angle: float) -> None:
        limits = SERVO_LIMITS[name]
        clamped = max(limits.min_angle, min(limits.max_angle, angle))
        physical_angle = 180.0 - clamped if limits.invert else clamped

        self.angles[name] = clamped
        self.command_log.append(("set_angle", name, clamped))

        if self._backend == "pca9685" and self._kit is not None:
            channel = SERVO_CHANNELS[name]
            self._kit.servo[channel].angle = physical_angle

    def move_smooth(self, name: str, target_angle: float, delay: float = 0.01) -> None:
        current = self.angles[name]
        limits = SERVO_LIMITS[name]
        target = max(limits.min_angle, min(limits.max_angle, target_angle))

        if abs(target - current) < 0.5:
            self.set_angle(name, target)
            return

        step = SERVO_STEP if target > current else -SERVO_STEP

        while abs(target - current) > abs(step):
            current += step
            self.set_angle(name, current)
            time.sleep(delay)

        self.set_angle(name, target)

    def get_angle(self, name: str) -> float:
        return self.angles[name]

    def apply_tracking_adjustment(self, head_yaw_delta: float, base_yaw_delta: float) -> None:
        self.move_smooth("head_yaw", self.angles["head_yaw"] + head_yaw_delta)
        self.move_smooth("base_yaw", self.angles["base_yaw"] + base_yaw_delta)

    def track_face_x_head_only(self, x: int, frame_width: int = None) -> None:
        frame_width = frame_width or TRACKING_CONFIG["frame_width"]
        center_x = frame_width / 2
        error_x = x - center_x

        deadband = 30
        max_step = 3.0
        head_gain = 0.03

        if abs(error_x) <= deadband:
            return

        head_delta = -(error_x * head_gain)
        head_delta = max(-max_step, min(max_step, head_delta))

        print(
            f"x={x:.1f}, error_x={error_x:.1f}, "
            f"head_delta={head_delta:.2f}, head_angle={self.angles['head_yaw']:.1f}"
        )

        self.move_smooth("head_yaw", self.angles["head_yaw"] + head_delta)  
    def set_hands_pose(self, left_hand: float, right_hand: float, smooth: bool = False) -> None:
        if smooth:
            self.move_smooth("left_hand", left_hand)
            self.move_smooth("right_hand", right_hand)
        else:
            self.set_angle("left_hand", left_hand)
            self.set_angle("right_hand", right_hand)

    def neutral_pose(self, smooth: bool = False) -> None:
        for name, limits in SERVO_LIMITS.items():
            if smooth:
                self.move_smooth(name, limits.neutral_angle)
            else:
                self.set_angle(name, limits.neutral_angle)

    def get_pose(self) -> Dict[str, float]:
        return dict(self.angles)

    def backend(self) -> str:
        return self._backend