
import json
import re
import requests

from weather_tools import get_weather
from github_tools import get_repository_info


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:1b"


def stream_general_answer(question):
    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Answer clearly and accurately."
        },
        {
            "role": "user",
            "content": question
        }
    ]

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "stream": True,
                "options": {"temperature": 0.2}
            },
            stream=True,
            timeout=120
        )
        response.raise_for_status()

        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                content = chunk.get("message", {}).get("content", "")
                print(content, end="", flush=True)

    except requests.RequestException as error:
        print(f"Could not connect to Ollama: {error}")


def extract_weather_cities(question):
    match = re.search(
        r"(?:weather|temperature|forecast)\s+(?:in|for)\s+"
        r"([A-Za-z][A-Za-z .'-]*?)(?=,|\band\b|\balso\b|[?.!]|$)",
        question,
        re.IGNORECASE
    )

    if not match:
        return []

    # Support simple requests for two cities, e.g. "weather in Tokyo and Karachi".
    city_text = match.group(1).strip()
    cities = [part.strip() for part in re.split(r"\s+and\s+", city_text, flags=re.I)]

    return [city for city in cities if city]


def format_weather(data):
    if "error" in data:
        return f"Weather lookup failed: {data['error']}"

    day_status = "Daytime" if data["is_day"] else "Nighttime"

    return (
        f"Weather in {data['location']}, {data['country']}\n"
        f"Local time: {data['time']} ({data['timezone']})\n"
        f"Condition: {data['condition']}\n"
        f"Temperature: {data['temperature']} {data['temperature_unit']}\n"
        f"Feels like: {data['feels_like']} {data['temperature_unit']}\n"
        f"Humidity: {data['humidity']}%\n"
        f"Cloud cover: {data['cloud_cover']}%\n"
        f"Precipitation currently: {data['precipitation']} mm\n"
        f"Rain currently: {data['rain']} mm\n"
        f"Showers currently: {data['showers']} mm\n"
        f"Snowfall currently: {data['snowfall']} cm\n"
        f"Wind speed: {data['wind_speed']} {data['wind_speed_unit']}\n"
        f"Wind direction: {data['wind_direction']} degrees\n"
        f"Wind gusts: {data['wind_gusts']} {data['wind_speed_unit']}\n"
        f"Atmospheric pressure: {data['pressure']} hPa\n"
        f"Surface pressure: {data['surface_pressure']} hPa\n"
        f"Period: {day_status}\n"
        "\nSource: Open-Meteo. Current conditions are model-based estimates."
    )


def get_github_repository(question):
    text = question.lower()

    # Known repository alias used in this lesson.
    if "microsoft" in text and any(
        term in text for term in ["vs code", "vscode", "visual studio code"]
    ):
        return "microsoft", "vscode"

    # Accept an explicit GitHub URL.
    url_match = re.search(
        r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
        question,
        re.IGNORECASE
    )

    if url_match:
        return url_match.group(1), url_match.group(2).removesuffix(".git")

    # Accept owner/repository format.
    repo_match = re.search(
        r"([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
        question
    )

    if repo_match:
        return repo_match.group(1), repo_match.group(2)

    return None


def format_github(data):
    if not isinstance(data, dict):
        return f"Unexpected GitHub response: {data}"

    if data.get("error"):
        return f"GitHub lookup failed: {data['error']}"

    return (
        f"GitHub repository: {data.get('full_name', 'Unknown')}\n"
        f"Description: {data.get('description') or 'No description provided'}\n"
        f"Stars: {data.get('stargazers_count', data.get('stars', 'Unknown'))}\n"
        f"Forks: {data.get('forks_count', data.get('forks', 'Unknown'))}\n"
        f"Language: {data.get('language') or 'Not specified'}\n"
        f"Private: {data.get('private', 'Unknown')}\n"
        f"URL: {data.get('html_url', data.get('url', 'Unknown'))}"
    )


def run_assistant(question):
    cities = extract_weather_cities(question)

    wants_github = any(
        term in question.lower()
        for term in ["github", "repository", "repo", "vs code", "vscode"]
    )

    handled = False

    if cities:
        handled = True

        for city in cities:
            print(f"\n{format_weather(get_weather(city))}\n")

    if wants_github:
        handled = True
        repository = get_github_repository(question)

        if not repository:
            print(
                "\nI couldn't identify the repository. "
                "Please provide its GitHub URL or owner/repository.\n"
            )
        else:
            try:
                result = get_repository_info(*repository)
                print(f"\n{format_github(result)}\n")
            except requests.RequestException as error:
                print(f"\nGitHub lookup failed: {error}\n")

    if not handled:
        print()
        stream_general_answer(question)
        print("\n")


def main():
    print("Multi-Tool AI Assistant")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            question = input("You: ").strip()

            if question.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break

            if question:
                run_assistant(question)

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

        except requests.RequestException as error:
            print(f"\nAPI request failed: {error}\n")

        except Exception as error:
            print(f"\nSomething went wrong: {error}\n")


if __name__ == "__main__":
    main()
