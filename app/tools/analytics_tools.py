from mcp.server.fastmcp import FastMCP

from app.services.analytics_service import AnalyticsService
from app.utils.execution_logger import log_execution


def register_analytics_tools(mcp: FastMCP):

    analytics_service = AnalyticsService()

    @mcp.tool()
    @log_execution
    def get_execution_analytics() -> dict:
        """Analyze historical MCP tool execution performance,
        success rates, failures, response times and usage
        statistics using stored database records."""

        return analytics_service.get_execution_analytics()
