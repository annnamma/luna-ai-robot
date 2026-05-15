"""
conversation_manager.py

Conversation logic with placeholder routing.
"""

from typing import List
from state.robot_state import ConversationTurn


class ConversationManager:
    def __init__(self, simple_query_max_words: int = 8):
        self.simple_query_max_words = simple_query_max_words

    def decide_route(self, user_text: str) -> str:
        words = user_text.strip().split()
        if len(words) <= self.simple_query_max_words:
            return "local_fast_path"
        return "cloud_or_heavy_path"

    def generate_response(self, user_text: str, emotion: str) -> str:
        route = self.decide_route(user_text)
        lowered = user_text.lower()

        if "hello" in lowered or "hi" in lowered:
            return f"Hello. I am Luna. You look {emotion} today."
        if "name" in lowered:
            return "My name is Luna."
        if "how are you" in lowered:
            return f"I am feeling {emotion} and ready to help."
        if "bye" in lowered or "goodbye" in lowered:
            return "Goodbye. See you soon."
        if route == "local_fast_path":
            return f"I heard: {user_text}"
        return f"I need deeper thinking for: {user_text}"

    def handle_turn(self, user_text: str, emotion: str, timestamp: float) -> ConversationTurn:
        route = self.decide_route(user_text)
        response = self.generate_response(user_text, emotion)
        return ConversationTurn(
            user_text=user_text,
            assistant_text=response,
            timestamp=timestamp,
            route=route,
        )

    def summarize_history(self, history: List[ConversationTurn]) -> str:
        if not history:
            return "No conversation yet."
        return " | ".join(f"U:{t.user_text} A:{t.assistant_text}" for t in history)
