"""
hardware.py

Pi-ready hardware configuration for Luna.

This file should contain only hardware-related configuration and tuning values.
No control logic should be written here.

Adjust these values later during calibration on the real robot.
"""

from dataclasses import dataclass


# =========================================================
# SERVO DATA MODEL
# =========================================================
@dataclass(frozen=True)
class ServoLimits:
    min_angle: float
    max_angle: float
    neutral_angle: float
    invert: bool = False


# =========================================================
# I2C / PCA9685
# =========================================================
I2C_BUS = 1
PCA9685_ADDRESS = 0x40
PCA9685_FREQUENCY = 50  # Standard servo PWM frequency


# =========================================================
# SERVO CHANNEL MAPPING
# =========================================================
SERVO_CHANNELS = {
    "head_yaw": 0,
    "base_yaw": 1,
    "left_hand": 2,
    "right_hand": 3,
}


# =========================================================
# SERVO LIMITS
# =========================================================
SERVO_LIMITS = {
    "head_yaw": ServoLimits(
        min_angle=20.0,
        max_angle=140.0,
        neutral_angle=70.0,
        invert=False,
    ),
    "base_yaw": ServoLimits(
        min_angle=30.0,
        max_angle=150.0,
        neutral_angle=79.0,
        invert=False,
    ),
    "left_hand": ServoLimits(
        min_angle=0.0,
        max_angle=180.0,
        neutral_angle=180.0,
        invert=True,   # mounted opposite
    ),
    "right_hand": ServoLimits(
        min_angle=0.0,
        max_angle=180.0,
        neutral_angle=0.0,
        invert=False,
    ),
}


# =========================================================
# TRACKING / SERVO MOTION TUNING
# =========================================================
TRACKING_CONFIG = {
    "frame_width": 640,
    "frame_height": 480,
    "deadband_px": 35,
    "head_gain": 0.02,
    "base_gain": 0.008,
    "max_step_deg": 2.0,
    "face_lost_timeout_sec": 2.0,
}

# Generic servo motion tuning
SERVO_STEP = 2
SERVO_SMOOTHING = 0.2


# =========================================================
# LCD DISPLAY CONFIG
# =========================================================
LCD_CONFIG = {
    "width": 320,
    "height": 240,
    "rotation": 0,
    "backlight_percent": 80,
}

# Low-level LCD pin details for Raspberry Pi
LCD_SPI_PORT = 0
LCD_SPI_DEVICE = 0
LCD_DC_PIN = 25
LCD_RST_PIN = 27
LCD_BL_PIN = 22


# =========================================================
# CAMERA CONFIG
# =========================================================
CAMERA_CONFIG = {
    "default_width": 640,
    "default_height": 480,
    "default_fps": 20,
    "use_picamera2": True,
    "camera_index_fallback": 0,
}


# =========================================================
# AUDIO CONFIG
# =========================================================
# USB microphone input device index
# None = auto-detect
MIC_DEVICE_INDEX = None


# =========================================================
# TIMING / LOOP CONTROL
# =========================================================
MAIN_LOOP_DELAY = 0.01  # 10 ms main loop delay


# =========================================================
# POWER / HARDWARE NOTES
# =========================================================
# Documentation flag only: servos must use external power via PCA9685 V+
SERVO_POWER_EXTERNAL = True


# =========================================================
# DEBUG FLAGS
# =========================================================
DEBUG_SERVO = False
DEBUG_LCD = False
DEBUG_AUDIO = False