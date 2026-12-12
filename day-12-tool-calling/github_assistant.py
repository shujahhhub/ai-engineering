
from github_tools import get_repository_info

import requests
import json

GITHUB_TOOL = {
    "type": "function",
    "function": {
        "name": "get_repository_info",
        "description": (
            "Get real-time information about a public "
            "GitHub repository, including stars, forks, "
            "programming language, and description."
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
                    "description": "Repository name"
                }
            },
            "required": ["owner", "repository"]
        }
    }
}

TOOL_REGISTRY = {
    "get_repository_info": get_repository_info
}

def execute_tool(tool_name, arguments):
    tool = TOOL_REGISTRY.get(tool_name)

    if tool is None:
        return {"error": f"Unknown tool: {tool_name}"}

    try:
        return tool(**arguments)

    except TypeError as error:
        return {"error": f"Invalid tool arguments: {error}"}


OLLAMA_URL = "http://localhost:11434/api/chat"

MODEL = "llama3.2:1b"


def ask_model(question):
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": (
    question
    + "\n\nIf you use the GitHub tool, provide exactly "
      "two arguments: owner and repository. "
      "Owner must be the GitHub username or organization. "
      "Repository must be the exact repository slug. "
      "Do not include stars or any other properties."
)
            }
        ],
        "tools": [GITHUB_TOOL],
        "stream": False
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    return response.json()["message"]


if __name__ == "__main__":
    result = get_repository_info("microsoft", "vscode")
    print(result)
