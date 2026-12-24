import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.server"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            print("Connected to DevPilot successfully!")

            tools = await session.list_tools()

            print("\nAvailable Tools:")

            for tool in tools.tools:
                print(tool.name)

            test_cases = [
                ("health_check", {}),
                (
                    "get_repository_info",
                    {"owner": "microsoft", "repo": "vscode"}
                ),
                (
                    "get_repository_structure",
                    {"owner": "microsoft", "repo": "vscode"}
                )
            ]

            passed = 0
            failed = 0

            for tool_name, arguments in test_cases:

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
            print(f"Total Tests: {len(test_cases)}")
            print(f"Passed: {passed}")
            print(f"Failed: {failed}")


if __name__ == "__main__":
    asyncio.run(main())