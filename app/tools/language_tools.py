from app.utils.execution_logger import log_execution
from mcp.server.fastmcp import FastMCP
from app.services.language_service import LanguageService


def register_language_tools(mcp: FastMCP):

    language_service = LanguageService()

    @mcp.tool()
    @log_execution
    async def get_repository_languages(
        owner: str,
        repo: str
    ) -> dict:
        """Analyze programming language distribution
        and percentages of a GitHub repository."""

        return await language_service.get_repository_languages(
            owner, repo
        )