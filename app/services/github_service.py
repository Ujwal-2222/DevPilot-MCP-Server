import re

import httpx


class GitHubService:

    BASE_URL = "https://api.github.com"

    async def get_repository_info(
        self, owner: str, repo: str
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        url = f"{self.BASE_URL}/repos/{owner}/{repo}"

        headers = {
            "Accept": "application/vnd.github+json"
        }

        try:
            async with httpx.AsyncClient(
                timeout=15.0,
                follow_redirects=True
            ) as client:

                response = await client.get(
                    url, headers=headers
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

                return {
                    "name": data["full_name"],
                    "description": data["description"],
                    "language": data["language"],
                    "stars": data["stargazers_count"],
                    "forks": data["forks_count"],
                    "open_issues_and_prs": data["open_issues_count"],
                    "default_branch": data["default_branch"],
                    "url": data["html_url"]
                }

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "GitHub request timed out"
            ) from exc

        except httpx.HTTPError as exc:
            raise RuntimeError(
                "Failed to retrieve GitHub repository"
            ) from exc
    async def get_repository_structure(
        self,
        owner: str,
        repo: str
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        url = f"{self.BASE_URL}/repos/{owner}/{repo}/contents"

        headers = {
            "Accept": "application/vnd.github+json"
        }

        try:
            async with httpx.AsyncClient(
                timeout=15.0,
                follow_redirects=True
            ) as client:

                response = await client.get(
                    url, headers=headers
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

                folders = []
                files = []

                for item in data:
                    if item["type"] == "dir":
                        folders.append(item["name"])

                    elif item["type"] == "file":
                        files.append(item["name"])

                return {
                    "repository": f"{owner}/{repo}",
                    "total_folders": len(folders),
                    "total_files": len(files),
                    "folders": sorted(folders),
                    "files": sorted(files),
                    "possibly_truncated": len(data) >= 1000
                }

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "GitHub request timed out"
            ) from exc

        except httpx.HTTPError as exc:
            raise RuntimeError(
                "Failed to retrieve repository structure"
            ) from exc