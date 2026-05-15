import unittest
from perception.camera import Camera
from perception.face_detection import FaceDetector
from perception.face_tracking import FaceTracker
from actions.servo_controller import ServoController
from actions.lcd_display import LCDDisplay
from behaviors.track_face_behavior import TrackFaceBehavior


class TestTrackFaceBehavior(unittest.TestCase):
    def setUp(self):
        self.camera = Camera()
        self.detector = FaceDetector()
        self.tracker = FaceTracker(
            frame_width=640,
            frame_height=480,
            deadband_px=25,
            head_gain=0.08,
            base_gain=0.03,
            max_step_deg=5.0,
            smoothing=0.6,
            base_follow_threshold_px=80,
        )
        self.servos = ServoController()
        self.lcd = LCDDisplay()
        self.behavior = TrackFaceBehavior(
            self.detector,
            self.tracker,
            self.servos,
            self.lcd,
        )

        self.lcd.initialize()
        self.servos.initialize()
        self.camera.open()

    def tearDown(self):
        self.camera.close()

    def test_no_face_returns_unlocked(self):
        self.camera.load_script([
            {"faces": [], "emotion": {"label": "neutral", "confidence": 0.5}}
        ])

        frame = self.camera.read()
        result = self.behavior.step(frame, current_emotion="neutral")

        self.assertIsNone(result["target"])
        self.assertFalse(result["tracking_locked"])

    def test_face_detected_returns_locked(self):
        self.camera.load_script([
            {"faces": [{"face_id": 1, "center_x": 450, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.9}}
        ])

        frame = self.camera.read()
        result = self.behavior.step(frame, current_emotion="happy")

        self.assertIsNotNone(result["target"])
        self.assertTrue(result["tracking_locked"])
        self.assertIn("head_yaw", result)
        self.assertIn("base_yaw", result)

    def test_servo_changes_when_face_is_off_center(self):
        self.camera.load_script([
            {"faces": [{"face_id": 1, "center_x": 500, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.9}}
        ])

        old_head = self.servos.get_angle("head_yaw")
        old_base = self.servos.get_angle("base_yaw")

        frame = self.camera.read()
        result = self.behavior.step(frame, current_emotion="happy")

        self.assertTrue(result["tracking_locked"])
        self.assertNotEqual(self.servos.get_angle("head_yaw"), old_head)
        self.assertNotEqual(self.servos.get_angle("base_yaw"), old_base)

    def test_lcd_updates_to_current_emotion(self):
        self.camera.load_script([
            {"faces": [{"face_id": 1, "center_x": 450, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.9}}
        ])

        frame = self.camera.read()
        self.behavior.step(frame, current_emotion="happy")

        self.assertEqual(self.lcd.current_face, "happy")


if __name__ == "__main__":
    unittest.main()