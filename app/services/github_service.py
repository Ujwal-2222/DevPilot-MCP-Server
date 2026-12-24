import re

from app.services.github_client import GitHubClient


class GitHubService:

    def __init__(self):
        self.client = GitHubClient()

    def validate_repository(self, owner: str, repo: str):

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

    async def get_repository_info(
        self,
        owner: str,
        repo: str
    ) -> dict:

        self.validate_repository(owner, repo)

        response = await self.client.get(
            f"/repos/{owner}/{repo}"
        )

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

    async def get_repository_structure(
        self,
        owner: str,
        repo: str
    ) -> dict:

        self.validate_repository(owner, repo)

        response = await self.client.get(
            f"/repos/{owner}/{repo}/contents"
        )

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
