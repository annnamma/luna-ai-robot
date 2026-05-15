"""
track_face_behavior.py

Continuous face-tracking behavior.

Can be called every loop, even during:
- listening
- thinking
- speaking
"""

from typing import Optional, Dict, Any
from state.robot_state import Face


class TrackFaceBehavior:
    def __init__(self, detector, tracker, servo_controller, lcd_display):
        self.detector = detector
        self.tracker = tracker
        self.servo_controller = servo_controller
        self.lcd_display = lcd_display

    def step(self, frame, current_emotion: str = "attentive") -> Dict[str, Any]:
        faces = self.detector.detect_faces(frame)
        target: Optional[Face] = self.tracker.select_target(faces)

        if target is None:
            self.tracker.reset()
            self.lcd_display.show_face("searching", tracking_locked=False)
            return {
                "target": None,
                "tracking_locked": False,
                "head_yaw": self.servo_controller.get_angle("head_yaw"),
                "base_yaw": self.servo_controller.get_angle("base_yaw"),
            }

        adjustments = self.tracker.compute_servo_adjustments(target)
        self.servo_controller.apply_tracking_adjustment(
            head_yaw_delta=adjustments["head_yaw_delta"],
            base_yaw_delta=adjustments["base_yaw_delta"],
        )

        self.lcd_display.show_face(current_emotion, tracking_locked=True)

        return {
            "target": target,
            "tracking_locked": True,
            "head_yaw": self.servo_controller.get_angle("head_yaw"),
            "base_yaw": self.servo_controller.get_angle("base_yaw"),
            "error_x": adjustments["error_x"],
            "error_y": adjustments["error_y"],
            "head_yaw_delta": adjustments["head_yaw_delta"],
            "base_yaw_delta": adjustments["base_yaw_delta"],
        }