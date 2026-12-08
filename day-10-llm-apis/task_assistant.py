
import requests
import json
import time

from pydantic import BaseModel, Field, ValidationError
from typing import Literal

URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:1b"


# 1. Define the expected AI output
class Task(BaseModel):
    task: str = Field(min_length=3)
    priority: Literal["Low", "Medium", "High"]
    deadline: str
    notes: str


# 2. Conversation history
messages = [
    {
        "role": "system",
        "content": """
        You are an AI task management assistant.

        Extract task information from user messages.

        Return:
        - task
        - priority: Low, Medium, or High
        - deadline
        - notes

        If information is missing, use "Not specified".
        Return only the required structured data.
        """
    }
]


# 3. Send request with retry handling
def extract_task(user_input):

    messages.append({
        "role": "user",
        "content": user_input
    })

    payload = {
        "model": MODEL,
        "messages": messages,
        "format": Task.model_json_schema(),
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 200,
            "top_p": 0.9
        }
    }

    for attempt in range(3):

        try:
            start_time = time.perf_counter()

            response = requests.post(
                URL,
                json=payload,
                timeout=120
            )

            response.raise_for_status()

            content = response.json()["message"]["content"]

            # 4. Validate AI response
            task = Task.model_validate_json(content)

            elapsed = time.perf_counter() - start_time

            # 5. Save successful conversation
            messages.append({
                "role": "assistant",
                "content": content
            })

            print("\nValidated task:")
            print(json.dumps(task.model_dump(), indent=4))

            print(f"\nResponse time: {elapsed:.2f} seconds")

            return

        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout
        ) as error:

            print(f"Request failed: {error}")

            if attempt < 2:
                wait = 2 ** attempt
                print(f"Retrying in {wait} seconds...")
                time.sleep(wait)

        except requests.exceptions.HTTPError as error:
            print("HTTP error:", error)
            break

        except (ValidationError, ValueError, KeyError, TypeError) as error:
            print("Invalid AI response:", error)
            break

    # Remove the user message if the request failed
    messages.pop()


# 6. Interactive application
print("================================")
print("       AI TASK ASSISTANT")
print("================================")
print("Enter a task or type 'exit'.")

while True:

    user_input = input("\nYou: ").strip()

    if user_input.lower() in ["exit", "quit"]:
        print("Assistant: Goodbye!")
        break

    if not user_input:
        print("Please enter a task.")
        continue

    extract_task(user_input)
