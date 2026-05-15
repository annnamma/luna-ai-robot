import unittest
from actions.servo_controller import ServoController


class TestMockServo(unittest.TestCase):
    def test_neutral_pose_exists(self):
        servos = ServoController()
        servos.initialize()
        servos.neutral_pose()

        self.assertEqual(servos.get_angle("head_yaw"), 90.0)
        self.assertEqual(servos.get_angle("base_yaw"), 90.0)
        self.assertEqual(servos.get_angle("left_hand"), 90.0)
        self.assertEqual(servos.get_angle("right_hand"), 90.0)

    def test_tracking_adjustment_changes_angles(self):
        servos = ServoController()
        old_head = servos.get_angle("head_yaw")
        old_base = servos.get_angle("base_yaw")

        servos.apply_tracking_adjustment(head_yaw_delta=-3.0, base_yaw_delta=-1.5)

        self.assertEqual(servos.get_angle("head_yaw"), old_head - 3.0)
        self.assertEqual(servos.get_angle("base_yaw"), old_base - 1.5)

    def test_clamping(self):
        servos = ServoController()
        servos.set_angle("head_yaw", 999.0)
        self.assertLessEqual(servos.get_angle("head_yaw"), 150.0)

    def test_get_pose(self):
        servos = ServoController()
        pose = servos.get_pose()

        self.assertIn("head_yaw", pose)
        self.assertIn("base_yaw", pose)
        self.assertIn("left_hand", pose)
        self.assertIn("right_hand", pose)


if __name__ == "__main__":
    unittest.main()