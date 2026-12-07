
import requests

URL = "http://localhost:11434/api/chat"

system_prompt = """
You are a professional AI and DevOps instructor.

Your job is to explain technical concepts clearly.

Rules:
1. Start with a simple definition.
2. Explain the problem being solved.
3. Give a practical example.
4. Mention one advantage and one limitation.
5. Avoid unnecessary explanations.
"""

user_prompt = """
Explain Kubernetes to a beginner.
Use a real-world analogy.
Include a simple architecture explanation.
Keep it concise.
"""

payload = {
    "model": "llama3.2:1b",
    "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ],
    "stream": False
}

response = requests.post(URL, json=payload, timeout=120)
response.raise_for_status()

answer = response.json()["message"]["content"]

print(answer)
