
import requests

URL = "http://localhost:11434/api/chat"

# 1. Actual Python function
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


# 2. Tell the LLM about our available tool
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform basic mathematical calculations",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                    "operation": {
                        "type": "string",
                        "enum": [
                            "add",
                            "subtract",
                            "multiply",
                            "divide"
                        ]
                    }
                },
                "required": ["a", "b", "operation"]
            }
        }
    }
]


# 3. Send user request and tool definition to Ollama
payload = {
    "model": "llama3.2:1b",
    "messages": [
        {
            "role": "user",
            "content": "Calculate 450 multiplied by 25."
        }
    ],
    "tools": tools,
    "stream": False
}

response = requests.post(URL, json=payload, timeout=120)
response.raise_for_status()

data = response.json()
message = data["message"]

print("LLM response:")
print(message)


# 4. Check whether the LLM requested a tool
tool_calls = message.get("tool_calls", [])

if tool_calls:

    for call in tool_calls:

        function_name = call["function"]["name"]
        arguments = call["function"]["arguments"]

        if function_name == "calculator":

            result = calculator(
                arguments["a"],
                arguments["b"],
                arguments["operation"]
            )

            print("\nTool executed!")
            print("Arguments:", arguments)
            print("Result:", result)

else:
    print("\nThe LLM did not request a tool.")
    print("Response:", message.get("content"))
