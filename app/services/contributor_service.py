import re

from app.services.github_client import GitHubClient


class ContributorService:

    def __init__(self):
        self.client = GitHubClient()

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
            raise ValueError(
                "Limit must be between 1 and 100"
            )

        response = await self.client.get(
            f"/repos/{owner}/{repo}/contributors",
            params={"per_page": limit}
        )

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