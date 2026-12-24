import re

from app.services.github_client import GitHubClient


class LanguageService:

    def __init__(self):
        self.client = GitHubClient()

    async def get_repository_languages(
        self,
        owner: str,
        repo: str
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        response = await self.client.get(
            f"/repos/{owner}/{repo}/languages"
        )

        data = response.json()

        total_bytes = sum(data.values())

        languages = []

        if total_bytes > 0:

            for language, size in data.items():

                percentage = round(
                    (size / total_bytes) * 100, 2
                )

                languages.append({
                    "language": language,
                    "bytes": size,
                    "percentage": percentage
                })

        languages.sort(
            key=lambda item: item["bytes"],
            reverse=True
        )

        return {
            "repository": f"{owner}/{repo}",
            "total_languages": len(languages),
            "total_bytes": total_bytes,
            "primary_language": (
                languages[0]["language"]
                if languages else None
            ),
            "languages": languages
        }