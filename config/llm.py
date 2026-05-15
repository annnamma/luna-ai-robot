LLM_CONFIG = {
    "backend": "ollama",
    "base_url": "http://localhost:11434",
    "model": "qwen2.5:1.5b",
    "system_prompt": (
        "You are Luna, a friendly tabletop robot assistant. "
        "Reply warmly, naturally, and briefly because your replies are spoken aloud."
    ),
    "max_turns": 5,
    "request_timeout": 120,
}