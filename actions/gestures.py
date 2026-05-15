"""
gestures.py

Robot gesture primitives for Luna.

These gestures are triggered by human reaction:
- detected human emotion
- conversation state
- greeting / goodbye
- speaking

They use ServoController public methods, so the implementation stays
compatible with both mock and real PCA9685 hardware backends.
"""

import time
from typing import Optional


class GestureController:
    def __init__(self, servo_controller):
        self.servos = servo_controller
        self._busy = False

    def is_busy(self) -> bool:
        return self._busy

    def neutral_pose(self) -> None:
        self.servos.neutral_pose()

    def attentive_pose(self) -> None:
        self.servos.set_angle("left_hand", 90)
        self.servos.set_angle("right_hand", 90)

    def listening_pose(self) -> None:
        self.servos.set_angle("left_hand", 95)
        self.servos.set_angle("right_hand", 85)

    def greeting(self) -> None:
        self._busy = True
        try:
            self.servos.set_angle("left_hand", 20)    # little lift
            self.servos.set_angle("right_hand", 160)  # little lift
            time.sleep(0.1)

            for angle in [150, 130, 150, 130, 160, 180]:
                self.servos.set_angle("right_hand", angle)
                time.sleep(0.08)
        finally:
            self.servos.set_angle("left_hand", 0)
            self.servos.set_angle("right_hand", 180)
            self._busy = False

    def happy(self) -> None:
        self._busy = True
        try:
            for _ in range(2):
                self.servos.set_hands_pose(120, 60)
                time.sleep(0.15)
                self.servos.set_hands_pose(70, 110)
                time.sleep(0.15)
            self.servos.set_hands_pose(90, 90)
        finally:
            self._busy = False

    def sad(self) -> None:
        self._busy = True
        try:
            self.servos.set_hands_pose(65, 115)
            time.sleep(0.3)
            self.servos.set_hands_pose(75, 105)
            time.sleep(0.3)
            self.servos.set_hands_pose(90, 90)
        finally:
            self._busy = False

    def excited(self) -> None:
        self._busy = True
        try:
            for _ in range(3):
                self.servos.set_hands_pose(130, 50)
                time.sleep(0.12)
                self.servos.set_hands_pose(80, 100)
                time.sleep(0.12)
            self.servos.set_hands_pose(90, 90)
        finally:
            self._busy = False

    def calm_acknowledge(self) -> None:
        self._busy = True
        try:
            self.servos.set_angle("left_hand", 100)
            time.sleep(0.12)
            self.servos.set_angle("left_hand", 90)
            time.sleep(0.12)
        finally:
            self._busy = False

    def speaking_motion(self, cycles: int = 1) -> None:
        self._busy = True
        try:
            for _ in range(cycles):
                self.servos.set_hands_pose(98, 82)
                time.sleep(0.1)
                self.servos.set_hands_pose(88, 98)
                time.sleep(0.1)
            self.servos.set_hands_pose(90, 90)
        finally:
            self._busy = False

    def goodbye(self) -> None:
        self._busy = True
        try:
            for angle in [100, 120, 100, 120, 90]:
                self.servos.set_angle("right_hand", angle)
                time.sleep(0.1)
            self.servos.neutral_pose()
        finally:
            self._busy = False

    def play_named_gesture(self, name: Optional[str]) -> None:
        if not name:
            return

        if name == "greeting":
            self.greeting()
        elif name == "happy":
            self.happy()
        elif name == "sad":
            self.sad()
        elif name == "excited":
            self.excited()
        elif name == "listening":
            self.listening_pose()
        elif name == "acknowledge":
            self.calm_acknowledge()
        elif name == "speaking":
            self.speaking_motion(cycles=1)
        elif name == "goodbye":
            self.goodbye()
        elif name == "neutral":
            self.neutral_pose()