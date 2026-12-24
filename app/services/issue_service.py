import re

from app.services.github_client import GitHubClient


class IssueService:

    def __init__(self):
        self.client = GitHubClient()

    async def get_open_issues(
        self,
        owner: str,
        repo: str,
        limit: int = 5
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        if not 1 <= limit <= 50:
            raise ValueError("Limit must be between 1 and 50")

        issues = []
        page = 1

        while len(issues) < limit:

            params = {
                "state": "open",
                "sort": "created",
                "direction": "desc",
                "per_page": 50,
                "page": page
            }

            response = await self.client.get(
                f"/repos/{owner}/{repo}/issues",
                params=params
            )

            data = response.json()

            for item in data:

                if "pull_request" in item:
                    continue

                issues.append({
                    "issue_number": item["number"],
                    "title": item["title"],
                    "description": (item.get("body") or "")[:500],
                    "state": item["state"],
                    "created_by": (
                        item.get("user") or {}
                    ).get("login"),
                    "assignees": [
                        user["login"]
                        for user in item.get("assignees") or []
                    ],
                    "labels": [
                        label["name"]
                        for label in item.get("labels") or []
                    ],
                    "comments": item["comments"],
                    "created_at": item["created_at"],
                    "url": item["html_url"]
                })

                if len(issues) >= limit:
                    break

            if "next" not in response.links:
                break

            page += 1

        return {
            "repository": f"{owner}/{repo}",
            "issues_returned": len(issues),
            "issues": issues
        }