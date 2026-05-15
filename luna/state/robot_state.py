"""
robot_state.py

Shared dataclasses for Luna.

These structures are used across:
- camera
- face detection
- emotion detection
- servo tracking
- speech / behavior logic
"""

from dataclasses import dataclass, field
from typing import Optional, List
import time


# =========================================================
# PERCEPTION OBJECTS
# =========================================================
@dataclass
class Face:
    face_id: int
    center_x: int
    center_y: int
    width: int
    height: int
    confidence: float = 0.0
    label: Optional[str] = None


@dataclass
class EmotionSnapshot:
    label: str
    confidence: float
    timestamp: float


@dataclass
class SpeechInputResult:
    text: str
    timestamp: float
    source: str = "microphone"


@dataclass
class SpeechOutputResult:
    text: str
    timestamp: float
    backend: str = "unknown"


# =========================================================
# ROBOT RUNTIME STATE
# =========================================================
@dataclass
class RobotState:
    mode: str = "idle"

    # perception
    current_face: Optional[Face] = None
    detected_faces: List[Face] = field(default_factory=list)
    last_face_seen_at: Optional[float] = None

    current_emotion: Optional[EmotionSnapshot] = None

    # identity / interaction
    current_person_name: Optional[str] = None
    wake_word_detected: bool = False

    # speech
    last_heard_text: str = ""
    last_spoken_text: str = ""

    # tracking / engagement
    tracking_locked: bool = False
    is_listening: bool = False
    is_speaking: bool = False

    # timing
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    last_interaction_at: float = field(default_factory=time.time)

    def touch(self) -> None:
        now = time.time()
        self.updated_at = now
        self.last_interaction_at = now

    def set_face(self, face: Optional[Face]) -> None:
        self.current_face = face
        if face is not None:
            self.last_face_seen_at = time.time()
            self.tracking_locked = True
        else:
            self.tracking_locked = False
        self.updated_at = time.time()

    def set_faces(self, faces: List[Face]) -> None:
        self.detected_faces = faces
        if faces:
            self.set_face(faces[0])
        else:
            self.set_face(None)

    def set_emotion(self, emotion: Optional[EmotionSnapshot]) -> None:
        self.current_emotion = emotion
        self.updated_at = time.time()

    def set_heard_text(self, text: str) -> None:
        self.last_heard_text = text
        self.updated_at = time.time()
        self.last_interaction_at = self.updated_at

    def set_spoken_text(self, text: str) -> None:
        self.last_spoken_text = text
        self.updated_at = time.time()
        self.last_interaction_at = self.updated_at