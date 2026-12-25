import asyncio

from datetime import datetime, timezone

from app.services.github_service import GitHubService
from app.services.health_service import HealthService
from app.services.language_service import LanguageService
from app.services.commit_service import CommitService
from app.services.contributor_service import ContributorService
from app.services.issue_service import IssueService
from app.services.pull_request_service import PullRequestService


class IntelligenceService:

    def __init__(self):
        self.github = GitHubService()
        self.health = HealthService()
        self.languages = LanguageService()
        self.commits = CommitService()
        self.contributors = ContributorService()
        self.issues = IssueService()
        self.pull_requests = PullRequestService()

    async def generate_repository_report(
        self,
        owner: str,
        repo: str
    ) -> dict:

        self.github.validate_repository(owner, repo)

        overview = await self.github.get_repository_info(
            owner, repo
        )

        tasks = {
            "structure": self.github.get_repository_structure(
                owner, repo
            ),
            "health": self.health.get_repository_health(
                owner, repo
            ),
            "languages": self.languages.get_repository_languages(
                owner, repo
            ),
            "commits": self.commits.get_recent_commits(
                owner, repo, 5
            ),
            "contributors": self.contributors.get_contributors(
                owner, repo, 5
            ),
            "issues": self.issues.get_open_issues(
                owner, repo, 5
            ),
            "pull_requests": self.pull_requests.get_pull_requests(
                owner, repo, "open", 5
            )
        }

        results = await asyncio.gather(
            *tasks.values(),
            return_exceptions=True
        )

        sections = {}
        errors = {}

        for name, result in zip(tasks.keys(), results):

            if isinstance(result, asyncio.CancelledError):
                raise result

            if isinstance(result, Exception):
                errors[name] = type(result).__name__
                sections[name] = None

            else:
                sections[name] = result

        health = sections["health"] or {}
        languages = sections["languages"] or {}
        structure = sections["structure"] or {}
        commits = sections["commits"] or {}
        contributors = sections["contributors"] or {}
        issues = sections["issues"] or {}
        pull_requests = sections["pull_requests"] or {}

        recommendations = list(
            health.get("recommendations", [])
        )

        if not overview.get("description"):
            recommendations.append(
                "Add a meaningful repository description."
            )

        if structure.get("possibly_truncated"):
            recommendations.append(
                "Review the full repository tree for deeper analysis."
            )

        report = {
            "report_title": "DevPilot Repository Intelligence Report",

            "generated_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "report_status": (
                "partial" if errors else "complete"
            ),

            "repository": f"{owner}/{repo}",

            "executive_summary": {
                "primary_language": overview.get("language"),
                "health_score": health.get("health_score"),
                "grade": health.get("grade"),
                "assessment": health.get("assessment"),
                "stars": overview.get("stars"),
                "forks": overview.get("forks"),
                "total_languages": languages.get("total_languages"),
                "days_since_last_commit": health.get(
                    "days_since_last_commit"
                ),
                "top_contributor": contributors.get(
                    "top_contributor"
                )
            },

            "repository_overview": overview,

            "repository_structure": sections["structure"],

            "health_analysis": sections["health"],

            "technology_stack": languages.get(
                "languages", []
            ),

            "recent_commits": commits.get(
                "commits", []
            ),

            "top_contributors": contributors.get(
                "contributors", []
            ),

            "recent_open_issues": issues.get(
                "issues", []
            ),

            "recent_open_pull_requests": pull_requests.get(
                "pull_requests", []
            ),

            "recommendations": list(
                dict.fromkeys(recommendations)
            ),

            "unavailable_sections": errors
        }

        return report
