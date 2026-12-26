import html
import re


class MarkdownReportGenerator:

    @staticmethod
    def clean(value):

        if value is None:
            return "N/A"

        text = " ".join(str(value).split())

        text = html.escape(text)

        return re.sub(
            r"([\\`*_\[\]{}()#+.!|>~-])",
            r"\\\1",
            text
        )

    @classmethod
    def generate(cls, report: dict) -> str:

        clean = cls.clean

        summary = report.get("executive_summary") or {}
        overview = report.get("repository_overview") or {}
        health = report.get("health_analysis") or {}
        structure = report.get("repository_structure") or {}

        lines = [
            "# DevPilot Repository Intelligence Report",
            "",
            f"**Repository:** {clean(report.get('repository'))}",
            "",
            f"**Generated:** {clean(report.get('generated_at'))}",
            "",
            f"**Report Status:** {clean(report.get('report_status'))}",
            "",
            "---",
            "",
            "## 1. Executive Summary",
            "",
            "| Metric | Value |",
            "|---|---|"
        ]

        metrics = {
            "Primary Language": summary.get("primary_language"),
            "Health Score": summary.get("health_score"),
            "Grade": summary.get("grade"),
            "Assessment": summary.get("assessment"),
            "Stars": summary.get("stars"),
            "Forks": summary.get("forks"),
            "Languages": summary.get("total_languages"),
            "Top Contributor": summary.get("top_contributor"),
            "Days Since Last Commit": summary.get(
                "days_since_last_commit"
            )
        }

        for name, value in metrics.items():
            lines.append(f"| {name} | {clean(value)} |")

        lines.extend([
            "",
            "## 2. Repository Overview",
            "",
            clean(overview.get("description")),
            "",
            "## 3. Repository Health Scorecard",
            "",
            "| Category | Score |",
            "|---|---|"
        ])

        for category, score in health.get(
            "score_breakdown", {}
        ).items():

            title = category.replace("_", " ").title()

            lines.append(
                f"| {clean(title)} | {clean(score)} |"
            )

        lines.extend([
            "",
            "## 4. Technology Stack",
            "",
            "| Language | Percentage | Code Bytes |",
            "|---|---|---|"
        ])

        for language in report.get("technology_stack", []):

            lines.append(
                f"| {clean(language['language'])} "
                f"| {language['percentage']}% "
                f"| {language['bytes']:,} |"
            )

        lines.extend([
            "",
            "## 5. Repository Structure",
            "",
            f"- Root folders: {clean(structure.get('total_folders'))}",
            f"- Root files: {clean(structure.get('total_files'))}",
            "",
            "### Directories",
            ""
        ])

        for folder in structure.get("folders", []):
            lines.append(f"- {clean(folder)}")

        lines.extend([
            "",
            "### Root Files",
            ""
        ])

        for file in structure.get("files", []):
            lines.append(f"- {clean(file)}")

        lines.extend([
            "",
            "## 6. Recent Development Activity",
            "",
            "| Commit | Author | Message |",
            "|---|---|---|"
        ])

        for commit in report.get("recent_commits", []):

            lines.append(
                f"| {clean(commit['commit_id'])} "
                f"| {clean(commit['author'])} "
                f"| {clean(commit['message'][:150])} |"
            )

        lines.extend([
            "",
            "## 7. Contributor Rankings",
            "",
            "| Rank | Contributor | Contributions |",
            "|---|---|---|"
        ])

        for contributor in report.get("top_contributors", []):

            lines.append(
                f"| {contributor['rank']} "
                f"| {clean(contributor['username'])} "
                f"| {contributor['contributions']} |"
            )

        lines.extend([
            "",
            "## 8. Recent Open Issues",
            ""
        ])

        issues = report.get("recent_open_issues", [])
        errors = report.get("unavailable_sections", {})

        if "issues" in errors:
            lines.append("Issue information unavailable.")

        elif not issues:
            lines.append("No open issues found.")

        else:
            for issue in issues:
                lines.append(
                    f"- #{issue['issue_number']} "
                    f"{clean(issue['title'])}"
                )

        lines.extend([
            "",
            "## 9. Open Pull Requests",
            ""
        ])

        pulls = report.get("recent_open_pull_requests", [])

        if "pull_requests" in errors:
            lines.append("Pull request information unavailable.")

        elif not pulls:
            lines.append("No open pull requests found.")

        else:
            for pr in pulls:
                lines.append(
                    f"- #{pr['pr_number']} "
                    f"{clean(pr['title'])} "
                    f"by {clean(pr['author'])}"
                )

        lines.extend([
            "",
            "## 10. Improvement Recommendations",
            ""
        ])

        recommendations = report.get("recommendations", [])

        if recommendations:
            for number, recommendation in enumerate(
                recommendations, start=1
            ):
                lines.append(
                    f"{number}. {clean(recommendation)}"
                )
        else:
            lines.append("No recommendations generated.")

        if errors:
            lines.extend([
                "",
                "## Unavailable Analysis Sections",
                ""
            ])

            for section in errors:
                lines.append(f"- {clean(section)}")

        lines.extend([
            "",
            "---",
            "",
            "## Methodology",
            "",
            "Health scores are based on repository indicators "
            "including documentation, testing, automation, "
            "licensing, contributors and recent activity.",
            "",
            "File presence does not guarantee implementation "
            "quality, security or test effectiveness.",
            "",
            "---",
            "",
            "*Generated by DevPilot MCP Server*",
            ""
        ])

        return "\n".join(lines)
