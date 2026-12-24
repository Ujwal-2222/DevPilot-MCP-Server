import re

import httpx


class IssueService:

    BASE_URL = "https://api.github.com"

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

        url = f"{self.BASE_URL}/repos/{owner}/{repo}/issues"

        headers = {
            "Accept": "application/vnd.github+json"
        }

        issues = []
        page = 1

        try:
            async with httpx.AsyncClient(
                timeout=15.0,
                follow_redirects=True
            ) as client:

                while len(issues) < limit:

                    params = {
                        "state": "open",
                        "sort": "created",
                        "direction": "desc",
                        "per_page": 50,
                        "page": page
                    }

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
                                for user in item.get("assignees", [])
                            ],
                            "labels": [
                                label["name"]
                                for label in item.get("labels", [])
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

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "GitHub request timed out"
            ) from exc

        except httpx.HTTPError as exc:
            raise RuntimeError(
                "Failed to retrieve GitHub issues"
            ) from exc