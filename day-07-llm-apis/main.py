
import requests


class OllamaClient:

    def __init__(self, model="llama3.2:1b"):
        self.model = model
        self.url = "http://localhost:11434/api/chat"

    def generate(self, prompt):

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        }

        response = requests.post(self.url, json=payload)
        response.raise_for_status()

        data = response.json()

        return data["message"]["content"]


# Create client
llm = OllamaClient()

# Ask questions dynamically
question = input("Ask the AI something: ")

answer = llm.generate(question)

print("\nAI Response:")
print(answer)
