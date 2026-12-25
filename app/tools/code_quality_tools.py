from app.utils.execution_logger import log_execution
from mcp.server.fastmcp import FastMCP
from app.services.code_quality_service import CodeQualityService


def register_code_quality_tools(mcp: FastMCP):

    quality_service = CodeQualityService()

    @mcp.tool()
    @log_execution
    async def analyze_code_quality(
        owner: str,
        repo: str,
        file_path: str
    ) -> dict:
        """Analyze Python source code from GitHub using AST.
        Detect maintainability issues, missing docstrings,
        excessive parameters and branching complexity.
        Return actionable improvement recommendations."""

        return await quality_service.analyze_code_quality(
            owner, repo, file_path
        )
