from app.utils.execution_logger import log_execution
from mcp.server.fastmcp import FastMCP
from app.services.github_service import GitHubService


def register_github_tools(mcp: FastMCP):

    github_service = GitHubService()

    @mcp.tool()
    @log_execution
    async def get_repository_info(
        owner: str,
        repo: str
    ) -> dict:
        """Get public GitHub repository information."""

        return await github_service.get_repository_info(
            owner, repo
        )

    @mcp.tool()
    @log_execution
    async def get_repository_structure(
        owner: str,
        repo: str
    ) -> dict:
        """Retrieve the root files and folders of a GitHub repository."""

        return await github_service.get_repository_structure(
            owner, repo
        )