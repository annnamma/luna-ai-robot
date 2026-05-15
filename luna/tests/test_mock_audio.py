import unittest
from perception.speech_input import SpeechInput
from actions.speaker import Speaker


class TestMockAudio(unittest.TestCase):
    def test_speech_input_script(self):
        speech = SpeechInput()
        speech.load_script(["hello", "bye"])
        speech.start_listening()

        self.assertEqual(speech.transcribe_once(), "hello")
        self.assertEqual(speech.transcribe_once(), "bye")
        self.assertIsNone(speech.transcribe_once())

    def test_speaker_log(self):
        speaker = Speaker()
        speaker.initialize()
        speaker.speak("Hello from Luna")
        self.assertEqual(speaker.last_utterance(), "Hello from Luna")


if __name__ == "__main__":
    unittest.main()