
import requests


def get_repository_info(owner, repository):
    url = f"https://api.github.com/repos/{owner}/{repository}"

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        data = response.json()

        return {
            "name": data["full_name"],
            "description": data["description"],
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            "language": data["language"],
            "is_private": data["private"],
            "url": data["html_url"]
        }

    except requests.exceptions.HTTPError:
        return {"error": f"GitHub returned status {response.status_code}"}

    except requests.exceptions.RequestException as error:
        return {"error": str(error)}


if __name__ == "__main__":
    result = get_repository_info("microsoft", "vscode")

    print(result)
