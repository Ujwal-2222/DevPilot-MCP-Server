import re

from app.services.github_client import GitHubClient


class PullRequestService:

    def __init__(self):
        self.client = GitHubClient()

    async def get_pull_requests(
        self,
        owner: str,
        repo: str,
        state: str = "open",
        limit: int = 5
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        if state not in ("open", "closed", "all"):
            raise ValueError(
                "State must be open, closed or all"
            )

        if not 1 <= limit <= 50:
            raise ValueError("Limit must be between 1 and 50")

        params = {
            "state": state,
            "sort": "created",
            "direction": "desc",
            "per_page": limit
        }

        response = await self.client.get(
            f"/repos/{owner}/{repo}/pulls",
            params=params
        )

        data = response.json()

        pull_requests = []

        for item in data:

            status = (
                "merged"
                if item.get("merged_at")
                else item["state"]
            )

            pull_requests.append({
                "pr_number": item["number"],
                "title": item["title"],
                "author": (
                    item.get("user") or {}
                ).get("login"),
                "status": status,
                "is_draft": item.get("draft", False),
                "source_branch": item["head"]["ref"],
                "target_branch": item["base"]["ref"],
                "requested_reviewers": [
                    reviewer["login"]
                    for reviewer in
                    item.get("requested_reviewers") or []
                ],
                "requested_teams": [
                    team["slug"]
                    for team in
                    item.get("requested_teams") or []
                ],
                "created_at": item["created_at"],
                "updated_at": item["updated_at"],
                "merged_at": item.get("merged_at"),
                "url": item["html_url"]
            })

        return {
            "repository": f"{owner}/{repo}",
            "state_filter": state,
            "pull_requests_returned": len(pull_requests),
            "pull_requests": pull_requests
        }