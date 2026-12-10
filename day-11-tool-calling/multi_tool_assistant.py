
import requests
from tool_registry import execute_tool

URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:1b"

tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform mathematical calculations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"]
                    }
                },
                "required": ["a", "b", "operation"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "word_count",
            "description": "Count the words in a text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"}
                },
                "required": ["text"]
            }
        }
    }
]

messages = [
    {
        "role": "user",
        "content": "Calculate 450 multiplied by 25, then count the words in 'AI engineering is practical and exciting'."
    }
]

try:
    response = requests.post(
        URL,
        json={
            "model": MODEL,
            "messages": messages,
            "tools": tools,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()
    assistant_message = response.json()["message"]
    messages.append(assistant_message)

    tool_calls = assistant_message.get("tool_calls", [])

    if not tool_calls:
        print("Assistant:", assistant_message.get("content"))
    else:
        for call in tool_calls:
            function_name = call["function"]["name"]
            arguments = call["function"]["arguments"]

            result = execute_tool(function_name, arguments)

            print(f"{function_name} result:", result)

            messages.append({
                "role": "tool",
                "tool_name": function_name,
                "content": str(result)
            })

        final_response = requests.post(
            URL,
            json={
                "model": MODEL,
                "messages": messages,
                "tools": tools,
                "stream": False
            },
            timeout=120
        )

        final_response.raise_for_status()

        print("\nFinal answer:")
        print(final_response.json()["message"]["content"])

except requests.exceptions.RequestException as error:
    print("Ollama error:", error)
except (KeyError, TypeError, ValueError) as error:
    print("Response error:", error)
