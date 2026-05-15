"""
state_manager.py

Simple runtime state manager for Luna.

Keeps one shared RobotState object and provides safe update helpers.
"""

from typing import List, Optional

from luna.state.robot_state import RobotState, Face, EmotionSnapshot


class StateManager:
    def __init__(self):
        self._state = RobotState()

    def get_state(self) -> RobotState:
        return self._state

    def set_mode(self, mode: str) -> None:
        self._state.mode = mode
        self._state.touch()

    def update_faces(self, faces: List[Face]) -> None:
        self._state.set_faces(faces)

    def update_emotion(self, emotion: Optional[EmotionSnapshot]) -> None:
        self._state.set_emotion(emotion)

    def set_current_person(self, name: Optional[str]) -> None:
        self._state.current_person_name = name
        self._state.touch()

    def set_wake_word_detected(self, detected: bool) -> None:
        self._state.wake_word_detected = detected
        self._state.touch()

    def set_listening(self, value: bool) -> None:
        self._state.is_listening = value
        self._state.touch()

    def set_speaking(self, value: bool) -> None:
        self._state.is_speaking = value
        self._state.touch()

    def set_last_heard_text(self, text: str) -> None:
        self._state.set_heard_text(text)

    def set_last_spoken_text(self, text: str) -> None:
        self._state.set_spoken_text(text)

    def clear_face(self) -> None:
        self._state.set_face(None)

    def reset_interaction_flags(self) -> None:
        self._state.wake_word_detected = False
        self._state.is_listening = False
        self._state.is_speaking = False
        self._state.touch()