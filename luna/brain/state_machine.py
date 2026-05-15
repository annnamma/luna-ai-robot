"""
state_machine.py

Finite state machine for Luna's main behavior flow.
"""

from enum import Enum


class RobotMode(str, Enum):
    IDLE = "idle"
    WAKE = "wake"
    SEARCH_FACE = "search_face"
    TRACK_FACE = "track_face"
    SAMPLE_EMOTION = "sample_emotion"
    START_CONVERSATION = "start_conversation"
    LISTEN = "listen"
    THINK = "think"
    SPEAK = "speak"
    GOODBYE = "goodbye"


class StateMachine:
    def __init__(self):
        self.state = RobotMode.IDLE

    def set_state(self, new_state: RobotMode) -> None:
        self.state = new_state

    def transition(self, event: str) -> RobotMode:
        if self.state == RobotMode.IDLE and event == "wake":
            self.state = RobotMode.WAKE
        elif self.state == RobotMode.WAKE and event == "ready":
            self.state = RobotMode.SEARCH_FACE
        elif self.state == RobotMode.SEARCH_FACE and event == "face_found":
            self.state = RobotMode.TRACK_FACE
        elif self.state == RobotMode.SEARCH_FACE and event == "timeout":
            self.state = RobotMode.GOODBYE
        elif self.state == RobotMode.TRACK_FACE and event == "stable_lock":
            self.state = RobotMode.SAMPLE_EMOTION
        elif self.state == RobotMode.TRACK_FACE and event == "face_lost":
            self.state = RobotMode.SEARCH_FACE
        elif self.state == RobotMode.SAMPLE_EMOTION and event == "emotion_ready":
            self.state = RobotMode.START_CONVERSATION
        elif self.state == RobotMode.SAMPLE_EMOTION and event == "face_lost":
            self.state = RobotMode.SEARCH_FACE
        elif self.state == RobotMode.START_CONVERSATION and event == "start_listening":
            self.state = RobotMode.LISTEN
        elif self.state == RobotMode.LISTEN and event == "heard_text":
            self.state = RobotMode.THINK
        elif self.state == RobotMode.LISTEN and event == "no_input":
            self.state = RobotMode.GOODBYE
        elif self.state == RobotMode.THINK and event == "response_ready":
            self.state = RobotMode.SPEAK
        elif self.state == RobotMode.SPEAK and event == "done_speaking":
            self.state = RobotMode.LISTEN
        elif self.state == RobotMode.SPEAK and event == "goodbye":
            self.state = RobotMode.GOODBYE
        return self.state
