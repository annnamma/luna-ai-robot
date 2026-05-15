import requests

class OllamaClient:

    def __init__(self):
        self.model = "qwen2.5:1.5b"

    def ask(self, prompt):

        try:

            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                }
            )

            return response.json()["response"]

        except Exception as e:
            print("Ollama error:", e)
            return "Sorry, I am having trouble thinking right now."
