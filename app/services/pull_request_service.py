import re

import httpx


class PullRequestService:

    BASE_URL = "https://api.github.com"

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

        url = f"{self.BASE_URL}/repos/{owner}/{repo}/pulls"

        headers = {
            "Accept": "application/vnd.github+json"
        }

        params = {
            "state": state,
            "sort": "created",
            "direction": "desc",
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

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "GitHub request timed out"
            ) from exc

        except httpx.HTTPError as exc:
            raise RuntimeError(
                "Failed to retrieve pull requests"
            ) from exc
        from mcp.server.fastmcp import FastMCP
from app.services.pull_request_service import PullRequestService


def register_pull_request_tools(mcp: FastMCP):

    pull_request_service = PullRequestService()

    @mcp.tool()
    async def get_pull_requests(
        owner: str,
        repo: str,
        state: str = "open",
        limit: int = 5
    ) -> dict:
        """Retrieve GitHub pull requests with author details,
        branch information, reviewers and merge status.
        Supported states are open, closed and all."""

        return await pull_request_service.get_pull_requests(
            owner, repo, state, limit
        )