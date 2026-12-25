from mcp.server.fastmcp import FastMCP

from app.services.intelligence_service import IntelligenceService
from app.utils.execution_logger import log_execution


def register_intelligence_tools(mcp: FastMCP):

    intelligence_service = IntelligenceService()

    @mcp.tool()
    @log_execution
    async def generate_repository_report(
        owner: str,
        repo: str
    ) -> dict:
        """Generate a comprehensive GitHub repository intelligence
        report including repository health, technology stack,
        contributors, commits, issues, pull requests, project
        structure and actionable improvement recommendations."""

        return await intelligence_service.generate_repository_report(
            owner, repo
        )
