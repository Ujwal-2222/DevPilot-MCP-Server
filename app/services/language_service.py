import re

import httpx


class LanguageService:

    BASE_URL = "https://api.github.com"

    async def get_repository_languages(
        self,
        owner: str,
        repo: str
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        url = f"{self.BASE_URL}/repos/{owner}/{repo}/languages"

        headers = {
            "Accept": "application/vnd.github+json"
        }

        try:
            async with httpx.AsyncClient(
                timeout=15.0,
                follow_redirects=True
            ) as client:

                response = await client.get(
                    url,
                    headers=headers
                )

                if response.status_code == 404:
                    raise ValueError(
                        "Repository not found or private"
                    )

                if response.status_code in (403, 429):
                    raise ValueError(
                        "GitHub access denied or rate limit reached"
                    )

                response.raise_for_status()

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

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "GitHub request timed out"
            ) from exc

        except httpx.HTTPError as exc:
            raise RuntimeError(
                "Failed to retrieve language statistics"
            ) from exc