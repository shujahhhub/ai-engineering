
prompts = [
    {
        "id": 1,
        "topic": "Python",
        "prompt": "Explain Python fundamentals",
        "active": True
    },
    {
        "id": 2,
        "topic": "RAG",
        "prompt": "Explain retrieval augmented generation",
        "active": True
    },
    {
        "id": 3,
        "topic": "AI Agents",
        "prompt": "Explain AI agents",
        "active": False
    }
]


def get_all_prompts():
    return prompts


def find_prompt(prompt_id: int):
    for prompt in prompts:
        if prompt["id"] == prompt_id:
            return prompt
    return None


def create_prompt(prompt_data):
    new_prompt = {
        "id": max(
            (p["id"] for p in prompts),
            default=0
        ) + 1,
        **prompt_data.model_dump()
    }

    prompts.append(new_prompt)
    return new_prompt
