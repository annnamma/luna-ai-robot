import unittest
from brain.emotion_state import EmotionState
from state.robot_state import EmotionSnapshot


class TestEmotionLogic(unittest.TestCase):
    def test_low_confidence_ignored(self):
        state = EmotionState(sample_window_size=3, min_confidence=0.6)
        state.add_sample(EmotionSnapshot(label="sad", confidence=0.4, timestamp=1.0))
        self.assertEqual(len(state.samples), 0)

    def test_majority_vote(self):
        state = EmotionState(sample_window_size=5, min_confidence=0.5)
        samples = [
            EmotionSnapshot("happy", 0.9, 1.0),
            EmotionSnapshot("happy", 0.8, 2.0),
            EmotionSnapshot("neutral", 0.7, 3.0),
            EmotionSnapshot("happy", 0.85, 4.0),
        ]
        for s in samples:
            state.add_sample(s)

        self.assertEqual(state.get_stable_emotion(), "happy")

    def test_refresh_if_ready(self):
        state = EmotionState(sample_window_size=3, min_confidence=0.5)
        state.add_sample(EmotionSnapshot("neutral", 0.9, 1.0))
        self.assertIsNone(state.refresh_if_ready())

        state.add_sample(EmotionSnapshot("neutral", 0.9, 2.0))
        state.add_sample(EmotionSnapshot("happy", 0.9, 3.0))
        self.assertEqual(state.refresh_if_ready(), "neutral")

    def test_reset(self):
        state = EmotionState(sample_window_size=3, min_confidence=0.5)
        state.add_sample(EmotionSnapshot("happy", 0.9, 1.0))
        state.reset()

        self.assertEqual(len(state.samples), 0)
        self.assertEqual(state.current_emotion, "neutral")


if __name__ == "__main__":
    unittest.main()