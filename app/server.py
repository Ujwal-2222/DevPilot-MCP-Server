from mcp.server.fastmcp import FastMCP
from app.tools.github_tools import register_github_tools

# Initialize MCP server
mcp = FastMCP("DevPilot")

# Register GitHub tools
register_github_tools(mcp)


@mcp.tool()
def health_check() -> dict:
    """Check whether the DevPilot MCP server is operational."""

    return {
        "status": "healthy",
        "server": "DevPilot",
        "version": "1.0.0",
        "message": "DevPilot MCP Server is running successfully"
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")