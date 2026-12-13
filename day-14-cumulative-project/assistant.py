
import re
import requests

from tools import get_weather_tool, get_github_tool


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:1b"


def ask_ollama(question):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ],
            "stream": False,
            "options": {"temperature": 0.2}
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["message"]["content"]


def format_weather(data):
    if "error" in data:
        return data["error"]

    return (
        f"Weather in {data['location']}, {data['country']}\n"
        f"Local time: {data['time']} ({data['timezone']})\n"
        f"Condition: {data['condition']}\n"
        f"Temperature: {data['temperature']} "
        f"{data['temperature_unit']}\n"
        f"Feels like: {data['feels_like']} "
        f"{data['temperature_unit']}\n"
        f"Humidity: {data['humidity']}%\n"
        f"Cloud cover: {data['cloud_cover']}%\n"
        f"Precipitation: {data['precipitation']} mm\n"
        f"Rain: {data['rain']} mm\n"
        f"Wind speed: {data['wind_speed']} "
        f"{data['wind_speed_unit']}\n"
        f"Wind direction: {data['wind_direction']} degrees\n"
        f"Wind gusts: {data['wind_gusts']} "
        f"{data['wind_speed_unit']}\n"
        f"Pressure: {data['pressure']} hPa\n"
        "Source: Open-Meteo (model-based current conditions)."
    )


def format_github(data):
    if data.get("error"):
        return data["error"]

    return (
        f"Repository: {data.get('full_name', 'Unknown')}\n"
        f"Description: {data.get('description') or 'No description'}\n"
        f"Stars: {data.get('stargazers_count', data.get('stars', 'Unknown'))}\n"
        f"Forks: {data.get('forks_count', data.get('forks', 'Unknown'))}\n"
        f"Language: {data.get('language') or 'Not specified'}\n"
        f"URL: {data.get('html_url', data.get('url', 'Unknown'))}"
    )


def get_weather_city(question):
    match = re.search(
        r"(?:weather|temperature|forecast)\s+(?:in|for)\s+"
        r"([A-Za-z][A-Za-z .'-]*?)(?=,|\band\b|\balso\b|[?.!]|$)",
        question,
        re.IGNORECASE
    )

    return match.group(1).strip() if match else None


def get_repository(question):
    text = question.lower()

    if "microsoft" in text and any(
        word in text for word in ["vscode", "vs code", "visual studio code"]
    ):
        return "microsoft", "vscode"

    match = re.search(
        r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
        question,
        re.IGNORECASE
    )

    if match:
        return match.group(1), match.group(2).removesuffix(".git")

    match = re.search(
        r"([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
        question
    )

    if match:
        return match.group(1), match.group(2)

    return None


def run_assistant(question):
    answer_parts = []
    tools_used = []

    lower_question = question.lower()

    weather_city = get_weather_city(question)

    wants_github = any(
        word in lower_question
        for word in ["github", "repository", "repo", "vscode", "vs code"]
    )

    if weather_city:
        weather_data = get_weather_tool(weather_city)
        answer_parts.append(format_weather(weather_data))
        tools_used.append("weather")

    if wants_github:
        repository = get_repository(question)

        if repository:
            github_data = get_github_tool(*repository)
            answer_parts.append(format_github(github_data))
            tools_used.append("github")
        else:
            answer_parts.append(
                "Please provide a GitHub repository URL or owner/repository."
            )

    if answer_parts:
        return "\n\n".join(answer_parts), ", ".join(tools_used)

    answer = ask_ollama(question)

    return answer, "ollama"
