from app.utils.execution_logger import log_execution
from mcp.server.fastmcp import FastMCP
from app.services.issue_service import IssueService


def register_issue_tools(mcp: FastMCP):

    issue_service = IssueService()

    @mcp.tool()
    @log_execution
    async def get_open_issues(
        owner: str,
        repo: str,
        limit: int = 5
    ) -> dict:
        """Retrieve open GitHub issues with descriptions,
        labels, assignees and comment counts."""

        return await issue_service.get_open_issues(
            owner, repo, limit
        )