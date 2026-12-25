from app.tools.intelligence_tools import register_intelligence_tools
from app.tools.analytics_tools import register_analytics_tools
from app.utils.execution_logger import log_execution
from app.tools.code_quality_tools import register_code_quality_tools
from app.tools.health_tools import register_health_tools
from mcp.server.fastmcp import FastMCP

from app.tools.github_tools import register_github_tools
from app.tools.commit_tools import register_commit_tools
from app.tools.language_tools import register_language_tools
from app.tools.contributor_tools import register_contributor_tools
from app.tools.issue_tools import register_issue_tools
from app.tools.pull_request_tools import register_pull_request_tools


mcp = FastMCP("DevPilot")


@mcp.tool()
@log_execution
def health_check() -> dict:
    """Check whether the DevPilot MCP server is operational."""

    return {
        "status": "healthy",
        "server": "DevPilot",
        "version": "1.0.0",
        "message": "DevPilot MCP Server is running successfully"
    }


# Register all MCP tools
register_github_tools(mcp)
register_commit_tools(mcp)
register_language_tools(mcp)
register_contributor_tools(mcp)
register_issue_tools(mcp)
register_pull_request_tools(mcp)
register_health_tools(mcp)
register_code_quality_tools(mcp)
register_analytics_tools(mcp)
register_intelligence_tools(mcp)


if __name__ == "__main__":
    mcp.run(transport="stdio")



