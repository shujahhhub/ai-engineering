
import requests
import time

URL = "http://localhost:11434/api/chat"

def ask_ai(prompt, max_retries=3):

    payload = {
        "model": "llama3.2:1b",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False
    }

    for attempt in range(max_retries):

        try:
            print(f"Attempt {attempt + 1}...")

            response = requests.post(
                URL,
                json=payload,
                timeout=60
            )

            response.raise_for_status()

            data = response.json()
            answer = data["message"]["content"]

            return answer

        except requests.exceptions.Timeout:
            print("Request timed out.")

        except requests.exceptions.ConnectionError:
            print("Cannot connect to Ollama.")

        except requests.exceptions.HTTPError as error:
            print("HTTP error:", error)
            break

        except (ValueError, KeyError, TypeError) as error:
            print("Invalid response:", error)
            break

        if attempt < max_retries - 1:
            wait_time = 2 ** attempt
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    return "AI request failed after retries."


result = ask_ai("Explain what an LLM is in simple words.")

print("\nFinal result:")
print(result)
