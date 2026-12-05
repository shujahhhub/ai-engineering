
import requests
import json


class OllamaClient:

    def __init__(self, model="llama3.2:1b"):

        self.model = model
        self.url = "http://localhost:11434/api/chat"

        self.messages = [
            {
                "role": "system",
                "content": (
                    "You are an expert technical teacher. "
                    "Explain concepts in simple language, "
                    "provide practical examples, and "
                    "break complicated topics into steps."
                )
            }
        ]


    def generate(self, prompt):

        self.messages.append({
            "role": "user",
            "content": prompt
        })

        payload = {
            "model": self.model,
            "messages": self.messages,
            "stream": True,
            "options": {
                "temperature": 0.3,
                "num_predict": 300
            }
        }

        try:

            with requests.post(
                self.url,
                json=payload,
                stream=True,
                timeout=(10, 180)
            ) as response:

                response.raise_for_status()

                answer = ""

                for line in response.iter_lines():

                    if line:

                        data = json.loads(line)

                        content = data.get(
                            "message", {}
                        ).get("content", "")

                        print(content, end="", flush=True)

                        answer += content

                print()

                self.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                return answer

        except requests.exceptions.Timeout:
            print("\nError: Request timed out.")

        except requests.exceptions.ConnectionError:
            print("\nError: Could not connect to Ollama.")

        except requests.exceptions.HTTPError as error:
            print(f"\nHTTP Error: {error}")

        except (ValueError, KeyError):
            print("\nError: Unexpected response format.")

        # Remove the unanswered user message after failure
        self.messages.pop()
        return None


print("AI Technical Assistant")
print("Type 'exit' to quit.")

llm = OllamaClient()

while True:

    question = input("\nYou: ").strip()

    if question.lower() == "exit":
        print("Goodbye!")
        break

    if not question:
        continue

    print("\nAI: ", end="")

    llm.generate(question)
