"""
perception.py

Defines all perception-related configuration for Luna.

No logic here.
Only configuration values for:
- camera
- face detection
- face tracking
- face recognition
- emotion detection
- wake word
- speech input
"""

# =========================================================
# CAMERA
# =========================================================
CAMERA_CONFIG = {
    "frame_width": 640,
    "frame_height": 480,
    "frame_scale": 1.0,
    "flip_horizontal": False,
    "flip_vertical": False,
    "fps": 20,
    "frame_skip": 2,
}


# =========================================================
# FACE DETECTION
# =========================================================
FACE_DETECTION_CONFIG = {
    "backend": "mediapipe",          # mediapipe / opencv / dnn
    "min_detection_confidence": 0.5,
    "model_selection": 0,
    "min_face_size": 50,
}


# =========================================================
# FACE TRACKING
# =========================================================
FACE_TRACKING_CONFIG = {
    "center_deadzone_x": 40,
    "center_deadzone_y": 30,
    "extreme_left": 80,
    "extreme_right": 560,
    "head_gain": 0.08,
    "base_gain": 0.03,
    "max_track_step": 5.0,
    "base_follow_threshold": 80,
}


# =========================================================
# FACE RECOGNITION
# =========================================================
FACE_RECOGNITION_CONFIG = {
    "backend": "face_recognition",
    "tolerance": 0.5,
    "frame_skip": 10,
    "enabled": False,
}


# =========================================================
# EMOTION DETECTION
# =========================================================
EMOTION_CONFIG = {
    "backend": "onnx",
    "model_path": "/home/luna/luna/models/facial_expression_recognition_mobilefacenet_2022july_int8.onnx",
    "frame_skip": 10,
    "sample_window": 4,
    "min_confidence": 0.45,
    "buffer_size": 7,
    "labels": [
        "angry",
        "disgust",
        "fearful",
        "happy",
        "neutral",
        "sad",
        "surprised",
    ],
}


# =========================================================
# WAKE WORD
# =========================================================
WAKE_WORD_CONFIG = {
    "backend": "porcupine",
    "wake_word": "luna",
    "sensitivity": 0.7,
    "enabled": False,
}


# =========================================================
# SPEECH INPUT
# =========================================================
SPEECH_INPUT_CONFIG = {
    "sample_rate": 16000,
    "silence_threshold": 500,
    "silence_duration": 1.0,
    "max_record_seconds": 5,
    "language": "en",
}


# =========================================================
# DEBUG FLAGS
# =========================================================
DEBUG_CONFIG = {
    "camera": False,
    "face": False,
    "tracking": False,
    "recognition": False,
    "emotion": False,
    "audio_input": False,
}