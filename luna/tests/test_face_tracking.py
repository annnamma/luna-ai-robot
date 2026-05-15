import unittest
from state.robot_state import Face
from perception.face_tracking import FaceTracker


class TestFaceTracking(unittest.TestCase):
    def setUp(self):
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

    def test_select_target_center_preferred(self):
        faces = [
            Face(face_id=1, center_x=100, center_y=100, width=60, height=60),
            Face(face_id=2, center_x=320, center_y=240, width=60, height=60),
        ]
        target = self.tracker.select_target(faces)
        self.assertIsNotNone(target)
        self.assertEqual(target.face_id, 2)

    def test_deadband_causes_no_motion(self):
        face = Face(face_id=1, center_x=330, center_y=240, width=60, height=60)
        result = self.tracker.compute_servo_adjustments(face)

        self.assertEqual(result["head_yaw_delta"], 0.0)
        self.assertEqual(result["base_yaw_delta"], 0.0)

    def test_head_moves_before_base_for_medium_offset(self):
        # error_x = 380 - 320 = 60, above deadband but below base_follow_threshold
        face = Face(face_id=1, center_x=380, center_y=240, width=60, height=60)
        result = self.tracker.compute_servo_adjustments(face)

        self.assertNotEqual(result["head_yaw_delta"], 0.0)
        self.assertEqual(result["base_yaw_delta"], 0.0)

    def test_base_follows_for_large_offset(self):
        # error_x = 500 - 320 = 180
        face = Face(face_id=1, center_x=500, center_y=240, width=60, height=60)
        result = self.tracker.compute_servo_adjustments(face)

        self.assertLess(result["head_yaw_delta"], 0.0)
        self.assertLess(result["base_yaw_delta"], 0.0)

    def test_max_step_clamp(self):
        face = Face(face_id=1, center_x=2000, center_y=240, width=60, height=60)
        result = self.tracker.compute_servo_adjustments(face)

        self.assertGreaterEqual(result["head_yaw_delta"], -5.0)
        self.assertGreaterEqual(result["base_yaw_delta"], -5.0)

    def test_reset_clears_tracking_memory(self):
        self.tracker.current_target_id = 99
        self.tracker._last_head_delta = -2.0
        self.tracker._last_base_delta = -1.0

        self.tracker.reset()

        self.assertIsNone(self.tracker.current_target_id)
        self.assertEqual(self.tracker._last_head_delta, 0.0)
        self.assertEqual(self.tracker._last_base_delta, 0.0)

    def test_same_target_is_preserved(self):
        self.tracker.current_target_id = 5
        faces = [
            Face(face_id=5, center_x=450, center_y=240, width=60, height=60),
            Face(face_id=2, center_x=320, center_y=240, width=60, height=60),
        ]
        target = self.tracker.select_target(faces)
        self.assertEqual(target.face_id, 5)

    def test_smoothing_reduces_jump(self):
        face = Face(face_id=1, center_x=500, center_y=240, width=60, height=60)

        first = self.tracker.compute_servo_adjustments(face)
        second = self.tracker.compute_servo_adjustments(face)

        self.assertLessEqual(abs(second["head_yaw_delta"]), 5.0)
        self.assertLessEqual(abs(second["base_yaw_delta"]), 5.0)
        self.assertLessEqual(abs(first["head_yaw_delta"]), 5.0)
        self.assertLessEqual(abs(first["base_yaw_delta"]), 5.0)


if __name__ == "__main__":
    unittest.main()