"""
behavior.py

Defines all behavior tuning, interaction rules, state constants,
emotion responses, gesture rules, and timing values for Luna.

No control logic should be written here.
Only behavior configuration.
"""

# =========================================================
# ROBOT STATES
# =========================================================
STATE_CONFIG = {
    "idle": "idle",
    "active": "active",
    "listening": "listening",
    "speaking": "speaking",
    "sleep": "sleep",
}


# =========================================================
# EMOTION -> RESPONSE
# =========================================================
EMOTION_RESPONSE_CONFIG = {
    "happy": "You look happy today!",
    "sad": "Hey... are you okay?",
    "angry": "Try to relax, everything will be fine.",
    "surprised": "Oh! That was unexpected!",
    "surprise": "Oh! That was unexpected!",   # keep for compatibility
    "neutral": "Hello there!",
    "fearful": "You seem a little worried.",
    "disgust": "Something seems uncomfortable.",
}


# =========================================================
# LCD EXPRESSION MAPPING
# =========================================================
EMOTION_TO_FACE_CONFIG = {
    "happy": "happy",
    "sad": "sad",
    "angry": "angry",
    "surprised": "surprised",
    "surprise": "surprised",   # compatibility
    "neutral": "neutral",
    "fearful": "sad",
    "disgust": "angry",
}


# =========================================================
# GESTURE CONTROL
# =========================================================
GESTURE_CONFIG = {
    "enabled": True,
    "on_greeting": True,
    "during_speech": True,
    "interval_sec": 5,
}


# =========================================================
# FACE INTERACTION LOGIC
# =========================================================
FACE_INTERACTION_CONFIG = {
    "face_lost_timeout_sec": 3,
    "require_face_for_interaction": True,
    "tracking_required": False,
}


# =========================================================
# TIMING / TIMEOUTS
# =========================================================
TIMING_CONFIG = {
    "idle_timeout_sec": 10,
    "sleep_timeout_sec": 30,
    "conversation_timeout_sec": 20,
    "greet_cooldown_sec": 10,
}


# =========================================================
# SPEECH CONTROL
# =========================================================
SPEECH_BEHAVIOR_CONFIG = {
    "interrupt_on_new_input": True,
    "max_response_length": 200,
    "allow_speech_without_wake_word": False,
}


# =========================================================
# WAKE / SLEEP PHRASES
# =========================================================
PHRASE_CONFIG = {
    "wake_phrases": ["luna", "hey luna"],
    "sleep_phrases": ["bye luna", "goodbye luna"],
    "greeting_phrases": [
        "Hello there!",
        "Hi, I am Luna.",
        "Nice to see you.",
    ],
}


# =========================================================
# IDLE / SLEEP DISPLAY BEHAVIOR
# =========================================================
DISPLAY_BEHAVIOR_CONFIG = {
    "idle_face": "neutral",
    "listening_face": "neutral",
    "speaking_face": "happy",
    "sleep_face": "sleep",
}


# =========================================================
# DEBUG FLAGS
# =========================================================
DEBUG_BEHAVIOR = False