"""
track_face_behavior.py

Tracks face and updates LCD + servos.
"""

from behaviors.base_behavior import BaseBehavior
from events.event_bus import event_bus
from utils.logger import logger


class TrackFaceBehavior(BaseBehavior):

    def __init__(self, servo_controller, lcd_display):
        self.servo = servo_controller
        self.lcd = lcd_display

        self.face_pos = None

        event_bus.subscribe("face_detected", self.on_face)
        event_bus.subscribe("face_lost", self.on_face_lost)

    def on_face(self, pos):
        self.face_pos = pos

    def on_face_lost(self, _):
        self.face_pos = None

    def update(self):

        if not self.face_pos:
            return

        x, y = self.face_pos

        # Move servos
        self.servo.track(x, y)

        # Update LCD eyes
        self.lcd.look(x, y)