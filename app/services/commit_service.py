import re

import httpx


class CommitService:

    BASE_URL = "https://api.github.com"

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
            raise ValueError("Limit must be between 1 and 20")

        url = f"{self.BASE_URL}/repos/{owner}/{repo}/commits"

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

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "GitHub request timed out"
            ) from exc

        except httpx.HTTPError as exc:
            raise RuntimeError(
                "Failed to retrieve commits"
            ) from exc