"""
hardware.py

Hardware-facing configuration values for Luna.

For this software-only version, these values are still useful because:
- they define servo limits and tracking tuning
- they preserve the same structure you can later reuse on Raspberry Pi

No real hardware access happens here.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ServoLimits:
    min_angle: float
    max_angle: float
    neutral_angle: float


SERVO_CHANNELS = {
    "head_yaw": 0,
    "base_yaw": 1,
    "left_hand": 2,
    "right_hand": 3,
}

SERVO_LIMITS = {
    "head_yaw": ServoLimits(min_angle=30.0, max_angle=150.0, neutral_angle=90.0),
    "base_yaw": ServoLimits(min_angle=20.0, max_angle=160.0, neutral_angle=90.0),
    "left_hand": ServoLimits(min_angle=0.0, max_angle=180.0, neutral_angle=90.0),
    "right_hand": ServoLimits(min_angle=0.0, max_angle=180.0, neutral_angle=90.0),
}

TRACKING_CONFIG = {
    "frame_width": 640,
    "frame_height": 480,
    "deadband_px": 25,
    "head_gain": 0.08,
    "base_gain": 0.04,
    "max_step_deg": 5.0,
    "face_lost_timeout_sec": 2.0,
}

LCD_CONFIG = {
    "width": 320,
    "height": 240,
    "default_face": "neutral",
}

CAMERA_CONFIG = {
    "default_width": 640,
    "default_height": 480,
    "default_fps": 15,
}
