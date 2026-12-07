
import requests
import json

URL = "http://localhost:11434/api/chat"

# This is the actual Python function our application can execute.
def calculate(a, b, operation):
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    else:
        raise ValueError("Unsupported operation")


# Describe the available tool to the model.
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Perform a basic mathematical calculation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number"
                    },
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


messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful assistant. "
            "Use the calculate tool for mathematical calculations."
        )
    },
    {
        "role": "user",
        "content": "What is 25 multiplied by 4? Use the calculator."
    }
]

payload = {
    "model": "llama3.2:1b",
    "messages": messages,
    "tools": tools,
    "stream": False
}

try:
    response = requests.post(URL, json=payload, timeout=180)
    response.raise_for_status()

    assistant_message = response.json()["message"]
    messages.append(assistant_message)

    tool_calls = assistant_message.get("tool_calls", [])

    if not tool_calls:
        print("The model did not request a tool.")
        print("Model response:", assistant_message.get("content", ""))
    else:
        for tool_call in tool_calls:
            function_name = tool_call["function"]["name"]
            arguments = tool_call["function"]["arguments"]

            # Allow only the function we explicitly support.
            if function_name != "calculate":
                raise ValueError("Unknown tool requested")

            # Validate arguments before executing.
            a = arguments["a"]
            b = arguments["b"]
            operation = arguments["operation"]

            if operation not in ["add", "subtract", "multiply", "divide"]:
                raise ValueError("Invalid operation")

            result = calculate(a, b, operation)

            print("Tool executed!")
            print("Result:", result)

            # Send the tool result back to the model.
            messages.append({
                "role": "tool",
                "content": str(result)
            })

        # Ask the model to produce its final response.
        final_payload = {
            "model": "llama3.2:1b",
            "messages": messages,
            "stream": False
        }

        final_response = requests.post(
            URL, json=final_payload, timeout=180
        )
        final_response.raise_for_status()

        print("\nFinal AI response:")
        print(final_response.json()["message"]["content"])

except (requests.exceptions.RequestException, ValueError, KeyError, TypeError) as error:
    print("Error:", error)
