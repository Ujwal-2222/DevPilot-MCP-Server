import re

from datetime import datetime, timezone
from pathlib import PurePosixPath

from app.services.github_client import GitHubClient
from app.utils.health_scorer import HealthScorer


class HealthService:

    def __init__(self):
        self.client = GitHubClient()

    async def get_repository_health(
        self,
        owner: str,
        repo: str
    ) -> dict:

        if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
            raise ValueError("Invalid repository owner")

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", repo) or repo in (".", ".."):
            raise ValueError("Invalid repository name")

        base = f"/repos/{owner}/{repo}"

        # Fetch repository information
        repo_response = await self.client.get(base)
        repo_data = repo_response.json()

        # Fetch latest commit
        commit_response = await self.client.get(
            f"{base}/commits",
            params={"per_page": 1}
        )

        commits = commit_response.json()

        if not commits:
            raise ValueError("No commits found")

        latest_commit = commits[0]["commit"]

        commit_date = datetime.fromisoformat(
            latest_commit["committer"]["date"].replace(
                "Z", "+00:00"
            )
        )

        days_since_last_commit = max(
            0,
            (datetime.now(timezone.utc) - commit_date).days
        )

        # Fetch repository file structure
        tree_sha = latest_commit["tree"]["sha"]

        tree_response = await self.client.get(
            f"{base}/git/trees/{tree_sha}",
            params={"recursive": "1"}
        )

        tree_data = tree_response.json()

        if tree_data.get("truncated"):
            raise ValueError(
                "Repository tree is incomplete. "
                "Cannot calculate a reliable score."
            )

        files = {
            item["path"].lower()
            for item in tree_data["tree"]
            if item["type"] == "blob"
        }

        # Check documentation
        has_readme = any(
            path in files
            for path in [
                "readme.md",
                "readme.rst",
                "readme",
                "docs/readme.md",
                ".github/readme.md"
            ]
        )

        # Check license
        has_license = bool(repo_data.get("license")) or any(
            path in files
            for path in [
                "license",
                "license.md",
                "license.txt",
                "copying"
            ]
        )

        # Check testing infrastructure
        has_tests = any(
            path.startswith(("tests/", "test/"))
            or PurePosixPath(path).name.startswith("test_")
            or path.endswith((
                "_test.py",
                ".test.js",
                ".test.ts",
                ".spec.js",
                ".spec.ts"
            ))
            for path in files
        )

        # Check GitHub Actions
        has_ci = any(
            path.startswith(".github/workflows/")
            and path.endswith((".yml", ".yaml"))
            for path in files
        )

        # Check contribution guidelines
        has_contributing = any(
            path in files
            for path in [
                "contributing.md",
                ".github/contributing.md",
                "docs/contributing.md"
            ]
        )

        # Fetch contributors
        contributor_response = await self.client.get(
            f"{base}/contributors",
            params={"per_page": 5}
        )

        contributors = (
            [] if contributor_response.status_code == 204
            else contributor_response.json()
        )

        # Five contributors earn maximum points
        contributor_count = len(contributors)

        # Calculate health score
        result = HealthScorer.calculate_score(
            has_readme=has_readme,
            has_license=has_license,
            has_tests=has_tests,
            has_ci=has_ci,
            has_contributing=has_contributing,
            contributor_count=contributor_count,
            days_since_last_commit=days_since_last_commit
        )

        return {
            "repository": f"{owner}/{repo}",
            "days_since_last_commit": days_since_last_commit,
            "indicators": {
                "readme": has_readme,
                "license": has_license,
                "tests": has_tests,
                "github_actions": has_ci,
                "contributing": has_contributing,
                "contributors_counted_up_to_5": contributor_count
            },
            **result
        }