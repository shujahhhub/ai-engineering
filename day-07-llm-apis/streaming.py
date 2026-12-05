
import requests

url = "http://localhost:11434/api/chat"

payload = {
    "model": "llama3.2:1b",
    "messages": [
        {
            "role": "user",
            "content": "Explain how Docker works."
        }
    ],
    "stream": True
}

with requests.post(url, json=payload, stream=True) as response:
    response.raise_for_status()

    for line in response.iter_lines():
        if line:
            import json

            data = json.loads(line)

            content = data.get("message", {}).get("content", "")

            print(content, end="", flush=True)

print()
