"""
reaction_manager.py

Maps human reaction + robot mode into Luna's visible reaction:
- LCD expression
- gesture choice
- behavior emphasis

This keeps emotional reaction logic out of main.py.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ReactionDecision:
    display_emotion: str
    gesture_name: Optional[str]
    should_speak_warmly: bool = True
    tracking_priority: str = "high"


class ReactionManager:
    def decide(
        self,
        robot_mode: str,
        human_emotion: str,
        face_locked: bool,
        speaking: bool = False,
        listening: bool = False,
        first_greeting: bool = False,
        goodbye: bool = False,
    ) -> ReactionDecision:
        if goodbye:
            return ReactionDecision(
                display_emotion="neutral",
                gesture_name="goodbye",
                should_speak_warmly=True,
                tracking_priority="low",
            )

        if first_greeting:
            return ReactionDecision(
                display_emotion="happy" if face_locked else "wake",
                gesture_name="greeting",
                should_speak_warmly=True,
                tracking_priority="high",
            )

        if listening:
            return ReactionDecision(
                display_emotion="attentive" if face_locked else "searching",
                gesture_name="listening" if face_locked else None,
                should_speak_warmly=True,
                tracking_priority="high",
            )

        if speaking:
            gesture = "speaking"
            if human_emotion == "happy":
                display = "happy"
            elif human_emotion == "sad":
                display = "sad"
            elif human_emotion == "surprise":
                display = "surprise"
            elif human_emotion == "angry":
                display = "neutral"
            else:
                display = "neutral"

            return ReactionDecision(
                display_emotion=display,
                gesture_name=gesture,
                should_speak_warmly=True,
                tracking_priority="medium",
            )

        if not face_locked:
            return ReactionDecision(
                display_emotion="searching",
                gesture_name=None,
                should_speak_warmly=True,
                tracking_priority="high",
            )

        if human_emotion == "happy":
            return ReactionDecision(
                display_emotion="happy",
                gesture_name="happy",
                should_speak_warmly=True,
                tracking_priority="medium",
            )

        if human_emotion == "sad":
            return ReactionDecision(
                display_emotion="sad",
                gesture_name="sad",
                should_speak_warmly=True,
                tracking_priority="medium",
            )

        if human_emotion == "surprise":
            return ReactionDecision(
                display_emotion="surprise",
                gesture_name="excited",
                should_speak_warmly=True,
                tracking_priority="medium",
            )

        if human_emotion == "angry":
            return ReactionDecision(
                display_emotion="neutral",
                gesture_name=None,
                should_speak_warmly=True,
                tracking_priority="high",
            )

        return ReactionDecision(
            display_emotion="neutral",
            gesture_name="acknowledge",
            should_speak_warmly=True,
            tracking_priority="high",
        )