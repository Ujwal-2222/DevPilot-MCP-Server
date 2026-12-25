import asyncio
import sys
sys.stdout.reconfigure(encoding="utf-8")
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

TEST_CASES = [
    ('generate_repository_report', {'owner': 'Ujwal-2222', 'repo': 'DevPilot-MCP-Server'}),
    ('get_execution_analytics', {}),
    ('analyze_code_quality', {'owner': 'Ujwal-2222', 'repo': 'DevPilot-MCP-Server', 'file_path': 'app/utils/health_scorer.py'}),
    ('get_repository_health', {'owner': 'Ujwal-2222', 'repo': 'DevPilot-MCP-Server'}),
        ("get_pull_requests", {"owner": "microsoft", "repo": "vscode", "state": "all", "limit": 3}),
    ("health_check", {}),
    (
        "get_repository_info",
        {"owner": "microsoft", "repo": "vscode"}
    ),
    (
        "get_repository_structure",
        {"owner": "microsoft", "repo": "vscode"}
    ),
    (
        "get_recent_commits",
        {
            "owner": "Ujwal-2222",
            "repo": "DevPilot-MCP-Server",
            "limit": 5
        }
    ),
    (
        "get_repository_languages",
        {"owner": "microsoft", "repo": "vscode"}
    ),
    (
        "get_contributors",
        {
            "owner": "microsoft",
            "repo": "vscode",
            "limit": 5
        }
    ),
    (
        "get_open_issues",
        {
            "owner": "microsoft",
            "repo": "vscode",
            "limit": 3
        }
    )
]

async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.server"]
    )

    passed = 0
    failed = 0

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            print("Connected to DevPilot successfully!")

            tools = await session.list_tools()

            print("\nAvailable Tools:")

            for tool in tools.tools:
                print(tool.name)

            for tool_name, arguments in TEST_CASES:
                print(f"\nTesting: {tool_name}")

                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                print(result.content[0].text)

                if result.isError:
                    print("FAILED")
                    failed += 1
                else:
                    print("PASSED")
                    passed += 1

    print("\n----- TEST SUMMARY -----")
    print(f"Total Tests: {len(TEST_CASES)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    asyncio.run(main())



