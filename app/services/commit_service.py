import re

from app.services.github_client import GitHubClient


class CommitService:

    def __init__(self):
        self.client = GitHubClient()

    async def get_recent_commits(
        self,
        owner: str,
        repo: str,
        limit: int = 5
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        if not 1 <= limit <= 20:
            raise ValueError(
                "Limit must be between 1 and 20"
            )

        response = await self.client.get(
            f"/repos/{owner}/{repo}/commits",
            params={"per_page": limit}
        )

        data = response.json()

        commits = []

        for item in data:

            commit = item["commit"]
            author = commit.get("author") or {}

            commits.append({
                "commit_id": item["sha"][:7],
                "author": author.get("name", "Unknown"),
                "message": commit["message"],
                "date": author.get("date"),
                "url": item["html_url"]
            })

        return {
            "repository": f"{owner}/{repo}",
            "commits_returned": len(commits),
            "commits": commits
        }