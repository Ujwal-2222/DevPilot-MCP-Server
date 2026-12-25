from app.utils.execution_logger import log_execution
from mcp.server.fastmcp import FastMCP
from app.services.commit_service import CommitService


def register_commit_tools(mcp: FastMCP):

    commit_service = CommitService()

    @mcp.tool()
    @log_execution
    async def get_recent_commits(
        owner: str,
        repo: str,
        limit: int = 5
    ) -> dict:
        """Retrieve recent commits from a public GitHub repository."""

        return await commit_service.get_recent_commits(
            owner, repo, limit
        )