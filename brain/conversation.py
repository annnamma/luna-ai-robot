from brain.ollama_client import OllamaClient

class ConversationManager:

    def __init__(self):

        self.ollama = OllamaClient()

    def generate_reply(self, user_name, user_text, emotion):

        prompt = f"""You are Luna, a friendly emotional robot.

You are talking to {user_name}.

User emotion: {emotion}

Rules:
- Speak naturally.
- Keep replies short.
- Never generate fake conversations.
- Match emotional tone.
- Maximum 2 sentences.

User said:
{user_text}

Luna:
"""

        return self.ollama.ask(prompt)