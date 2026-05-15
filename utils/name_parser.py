#!/usr/bin/python3
import re


def extract_name(text: str) -> str | None:
    if not text:
        return None

    cleaned = text.strip().lower()

    patterns = [
        r"my name is ([a-zA-Z]+(?: [a-zA-Z]+)?)",
        r"i am ([a-zA-Z]+(?: [a-zA-Z]+)?)",
        r"i'm ([a-zA-Z]+(?: [a-zA-Z]+)?)",
        r"this is ([a-zA-Z]+(?: [a-zA-Z]+)?)",
    ]

    for pattern in patterns:
        match = re.search(pattern, cleaned)
        if match:
            name = match.group(1).strip()
            return " ".join(part.capitalize() for part in name.split())

    words = re.findall(r"[a-zA-Z]+", cleaned)
    if 1 <= len(words) <= 2:
        return " ".join(word.capitalize() for word in words)

    return None