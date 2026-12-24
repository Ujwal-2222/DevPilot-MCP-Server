import re

import httpx


class ContributorService:

    BASE_URL = "https://api.github.com"

    async def get_contributors(
        self,
        owner: str,
        repo: str,
        limit: int = 10
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100")

        url = f"{self.BASE_URL}/repos/{owner}/{repo}/contributors"

        headers = {
            "Accept": "application/vnd.github+json"
        }

        params = {
            "per_page": limit
        }

        try:
            async with httpx.AsyncClient(
                timeout=15.0,
                follow_redirects=True
            ) as client:

                response = await client.get(
                    url,
                    headers=headers,
                    params=params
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

                data = (
                    [] if response.status_code == 204
                    else response.json()
                )

                contributors = []

                for rank, item in enumerate(data, start=1):

                    contributors.append({
                        "rank": rank,
                        "username": item.get("login"),
                        "contributions": item["contributions"],
                        "account_type": item.get("type"),
                        "profile_url": item.get("html_url")
                    })

                return {
                    "repository": f"{owner}/{repo}",
                    "contributors_returned": len(contributors),
                    "top_contributor": (
                        contributors[0]["username"]
                        if contributors else None
                    ),
                    "contributors": contributors
                }

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "GitHub request timed out"
            ) from exc

        except httpx.HTTPError as exc:
            raise RuntimeError(
                "Failed to retrieve contributors"
            ) from exc