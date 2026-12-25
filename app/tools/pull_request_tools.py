from app.utils.execution_logger import log_execution
from mcp.server.fastmcp import FastMCP
from app.services.pull_request_service import PullRequestService


def register_pull_request_tools(mcp: FastMCP):

    pull_request_service = PullRequestService()

    @mcp.tool()
    @log_execution
    async def get_pull_requests(
        owner: str,
        repo: str,
        state: str = "open",
        limit: int = 5
    ) -> dict:
        """Retrieve GitHub pull requests with author details,
        branch information, reviewers and merge status."""

        return await pull_request_service.get_pull_requests(
            owner, repo, state, limit
        )