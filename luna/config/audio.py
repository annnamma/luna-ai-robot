"""
audio.py

Audio configuration for Luna's software-only pipeline.
No real microphone or speaker access is required in this version.
"""

WHISPER_CONFIG = {
    "model_name": "whisper-placeholder",
    "sample_rate": 16000,
    "chunk_duration_sec": 3,
}

PIPER_CONFIG = {
    "voice_name": "piper-placeholder",
    "sample_rate": 22050,
}

ROUTING_CONFIG = {
    "simple_query_max_words": 8,
    "fallback_mode": "mock_local_llm",
}
