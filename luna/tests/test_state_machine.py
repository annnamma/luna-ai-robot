import unittest
from brain.state_machine import StateMachine, RobotMode


class TestStateMachine(unittest.TestCase):
    def test_normal_start_flow(self):
        sm = StateMachine()
        self.assertEqual(sm.state, RobotMode.IDLE)

        sm.transition("wake")
        self.assertEqual(sm.state, RobotMode.WAKE)

        sm.transition("ready")
        self.assertEqual(sm.state, RobotMode.SEARCH_FACE)

        sm.transition("face_found")
        self.assertEqual(sm.state, RobotMode.TRACK_FACE)

        sm.transition("stable_lock")
        self.assertEqual(sm.state, RobotMode.SAMPLE_EMOTION)

        sm.transition("emotion_ready")
        self.assertEqual(sm.state, RobotMode.START_CONVERSATION)

        sm.transition("start_listening")
        self.assertEqual(sm.state, RobotMode.LISTEN)

    def test_face_lost_path(self):
        sm = StateMachine()
        sm.set_state(RobotMode.TRACK_FACE)
        sm.transition("face_lost")
        self.assertEqual(sm.state, RobotMode.SEARCH_FACE)

    def test_goodbye_path(self):
        sm = StateMachine()
        sm.set_state(RobotMode.SPEAK)
        sm.transition("goodbye")
        self.assertEqual(sm.state, RobotMode.GOODBYE)


if __name__ == "__main__":
    unittest.main()