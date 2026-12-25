from app.utils.execution_logger import log_execution
from mcp.server.fastmcp import FastMCP
from app.services.health_service import HealthService


def register_health_tools(mcp: FastMCP):

    health_service = HealthService()

    @mcp.tool()
    @log_execution
    async def get_repository_health(
        owner: str,
        repo: str
    ) -> dict:
        """Evaluate repository health and provide recommendations."""

        return await health_service.get_repository_health(
            owner, repo
        )
