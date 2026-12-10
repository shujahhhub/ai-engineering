
import requests
import json

URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:1b"


# 1. Python calculator
def calculator(a, b, operation):

    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":
        if b == 0:
            return "Cannot divide by zero"
        return a / b

    return "Invalid operation"


# 2. Tool definition
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform mathematical calculations",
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
    }
]


# 3. Conversation history
messages = [
    {
        "role": "user",
        "content": "Calculate 450 multiplied by 25."
    }
]


try:

    # 4. First request to LLM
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

    # Preserve the assistant's tool-call message
    messages.append(assistant_message)

    tool_calls = assistant_message.get("tool_calls", [])

    if not tool_calls:
        print("Assistant:", assistant_message.get("content"))
    else:

        # 5. Execute requested tools
        for call in tool_calls:

            function_name = call["function"]["name"]
            arguments = call["function"]["arguments"]

            if function_name == "calculator":

                result = calculator(
                    arguments["a"],
                    arguments["b"],
                    arguments["operation"]
                )

                print("Tool result:", result)

                # 6. Send tool result back to conversation
                messages.append({
                    "role": "tool",
                    "tool_name": function_name,
                    "content": str(result)
                })

        # 7. Second request: LLM generates final answer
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

        final_answer = final_response.json()["message"]["content"]

        print("\nFinal AI answer:")
        print(final_answer)


except requests.exceptions.RequestException as error:
    print("Ollama request failed:", error)

except (KeyError, ValueError, TypeError) as error:
    print("Unexpected response:", error)
