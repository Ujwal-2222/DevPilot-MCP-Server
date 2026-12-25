from app.utils.execution_logger import log_execution
from mcp.server.fastmcp import FastMCP
from app.services.contributor_service import ContributorService


def register_contributor_tools(mcp: FastMCP):

    contributor_service = ContributorService()

    @mcp.tool()
    @log_execution
    async def get_contributors(
        owner: str,
        repo: str,
        limit: int = 10
    ) -> dict:
        """Retrieve and rank GitHub repository contributors
        based on their number of commits."""

        return await contributor_service.get_contributors(
            owner, repo, limit
        )