"""
audio.py

Audio configuration for Pi-ready Luna.

Covers:
- microphone recording
- faster-whisper speech-to-text
- Piper text-to-speech
- Porcupine wake word
- temporary audio paths
- simple routing config
"""

from pathlib import Path


# =========================================================
# BASE PATHS
# =========================================================
BASE_DIR = Path("/home/luna/luna")

TEMP_DIR = BASE_DIR / "temp_audio"
TEMP_DIR.mkdir(parents=True, exist_ok=True)

MODELS_DIR = BASE_DIR / "models"
VOICES_DIR = BASE_DIR / "voices"
WAKEWORDS_DIR = BASE_DIR / "wakewords"
BIN_DIR = BASE_DIR / "bin"

INPUT_WAV = TEMP_DIR / "input.wav"
OUTPUT_WAV = TEMP_DIR / "reply.wav"


# =========================================================
# MICROPHONE / RECORDING
# =========================================================
MIC_CONFIG = {
    "sample_rate": 16000,
    "channels": 1,
    "record_seconds": 5,
    "chunk_duration_sec": 4,
    "silence_threshold": 500,
    "device_index": None,   # None = auto-detect
}


# =========================================================
# STT: FASTER-WHISPER
# =========================================================
WHISPER_CONFIG = {
    "engine": "faster_whisper",
    "model_name": "tiny",           # tiny / base / small
    "language": "en",
    "sample_rate": 16000,
    "compute_type": "int8",         # good default for Pi CPU
    "beam_size": 1,
    "vad_filter": True,
}


# =========================================================
# TTS: PIPER
# =========================================================
PIPER_CONFIG = {
    "binary_path": "/home/luna/luna/venv/bin/piper",  # if installed in venv with pip install piper-tts
    "model_path": VOICES_DIR / "en_US-lessac-medium.onnx",
    "config_path": VOICES_DIR / "en_US-lessac-medium.onnx.json",
    "output_wav_path": "/tmp/luna_tts.wav",
    "sample_rate": 22050,
    "audio_player": "plughw:0,0",
}


# =========================================================
# WAKE WORD: PORCUPINE
# =========================================================
WAKE_WORD_CONFIG = {
    "engine": "porcupine",
    "access_key": "PUT_YOUR_ACCESS_KEY_HERE",
    "keyword_path": WAKEWORDS_DIR / "luna.ppn",
    # optional for non-English model:
    "model_path": None,
}


# =========================================================
# QUERY ROUTING
# =========================================================
ROUTING_CONFIG = {
    "simple_query_max_words": 8,
    "fallback_mode": "local_only_placeholder",
}