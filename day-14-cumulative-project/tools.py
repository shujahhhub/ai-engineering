
import requests


def get_weather_tool(city: str):
    from weather_tools import get_weather

    return get_weather(city)


def get_github_tool(owner: str, repository: str):
    from github_tools import get_repository_info

    return get_repository_info(owner, repository)
