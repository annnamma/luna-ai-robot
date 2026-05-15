import unittest
from brain.conversation_manager import ConversationManager


class TestConversationManager(unittest.TestCase):
    def setUp(self):
        self.manager = ConversationManager(simple_query_max_words=5)

    def test_route_short_query(self):
        route = self.manager.decide_route("hello luna")
        self.assertEqual(route, "local_fast_path")

    def test_route_long_query(self):
        route = self.manager.decide_route(
            "please explain how you process vision audio and state transitions"
        )
        self.assertEqual(route, "cloud_or_heavy_path")

    def test_name_response(self):
        response = self.manager.generate_response("what is your name", "happy")
        self.assertIn("Luna", response)

    def test_goodbye_response(self):
        response = self.manager.generate_response("goodbye", "neutral")
        self.assertIn("Goodbye", response)


if __name__ == "__main__":
    unittest.main()