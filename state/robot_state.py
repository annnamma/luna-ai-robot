"""
robot_state.py

Shared robot state dataclasses for Luna.
"""

from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class Face:
    face_id: int
    center_x: int
    center_y: int
    width: int
    height: int
    confidence: float = 1.0


@dataclass
class TrackingTarget:
    face: Optional[Face] = None
    last_seen_ts: float = 0.0
    is_locked: bool = False


@dataclass
class EmotionSnapshot:
    label: str
    confidence: float
    timestamp: float


@dataclass
class ConversationTurn:
    user_text: str
    assistant_text: str
    timestamp: float
    route: str


@dataclass
class RobotState:
    mode: str = "idle"
    is_awake: bool = False
    current_emotion: str = "neutral"
    target: TrackingTarget = field(default_factory=TrackingTarget)
    head_yaw: float = 90.0
    base_yaw: float = 90.0
    heard_text: str = ""
    last_response_text: str = ""
    conversation_history: List[ConversationTurn] = field(default_factory=list)