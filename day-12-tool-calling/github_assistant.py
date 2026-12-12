
import requests
import json

from github_tools import get_repository_info


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:1b"


# 1. Describe the available tool to the LLM
GITHUB_TOOL = {
    "type": "function",
    "function": {
        "name": "get_repository_info",
        "description": (
            "Retrieve real information about a public GitHub repository, "
            "including stars, forks, language, and description."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "owner": {
                    "type": "string",
                    "description": "GitHub username or organization"
                },
                "repository": {
                    "type": "string",
                    "description": "Exact GitHub repository name"
                }
            },
            "required": ["owner", "repository"]
        }
    }
}


# 2. Register the actual Python function
TOOL_REGISTRY = {
    "get_repository_info": get_repository_info
}


# 3. Execute tools safely
def execute_tool(tool_name, arguments):

    allowed_arguments = {"owner", "repository"}

    if tool_name not in TOOL_REGISTRY:
        return {"error": "Unknown tool requested"}

    if not isinstance(arguments, dict):
        return {"error": "Tool arguments must be an object"}

    if set(arguments.keys()) != allowed_arguments:
        return {"error": "Invalid tool arguments"}

    if not all(
        isinstance(arguments[key], str) and arguments[key].strip()
        for key in allowed_arguments
    ):
        return {"error": "Owner and repository must be non-empty strings"}

    try:
        return TOOL_REGISTRY[tool_name](**arguments)

    except Exception as error:
        return {"error": str(error)}


# 4. Communicate with Ollama
def ask_ollama(messages):

    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": [GITHUB_TOOL],
        "stream": False
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    return response.json()["message"]


# 5. Complete the tool-calling cycle
def run_assistant(question):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a GitHub assistant. "
                "Use the GitHub repository tool whenever the user "
                "asks for current repository information. "
                "Use the exact owner and repository names. "
                "Do not invent repository statistics."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ]

    # First LLM request: decide whether to call the tool
    assistant_message = ask_ollama(messages)

    tool_calls = assistant_message.get("tool_calls", [])

    # If no tool was requested, return the normal response
    if not tool_calls:
        return assistant_message.get("content", "No response generated.")

    # Preserve the assistant's tool-call message in conversation history
    messages.append(assistant_message)

    # Execute each requested tool
    for tool_call in tool_calls:

        function = tool_call["function"]

        function_name = function["name"]
        arguments = function["arguments"]

        print(f"\nExecuting tool: {function_name}")
        print("Arguments:", arguments)

        result = execute_tool(function_name, arguments)

        print("\nTool result:")
        print(json.dumps(result, indent=4))

        # Send the actual result back to the LLM
        messages.append({
            "role": "tool",
            "tool_name": function_name,
            "content": json.dumps(result)
        })

    # Second LLM request: generate the final answer
    final_message = ask_ollama(messages)

    return final_message.get("content", "No final answer generated.")


# 6. Run the application
if __name__ == "__main__":

    print("GitHub AI Assistant")
    print("-------------------")

    while True:

        question = input("\nAsk about a GitHub repository (or type exit): ")

        if question.lower().strip() == "exit":
            print("Goodbye!")
            break

        try:
            answer = run_assistant(question)

            print("\nAI Assistant:")
            print(answer)

        except requests.exceptions.RequestException as error:
            print("\nAPI connection error:", error)

        except Exception as error:
            print("\nApplication error:", error)
