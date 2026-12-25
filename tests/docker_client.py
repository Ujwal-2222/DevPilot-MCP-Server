import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from tests.test_client import TEST_CASES


async def main():

    server_params = StdioServerParameters(
        command="docker",
        args=[
            "compose",
            "--env-file", ".env",
            "--env-file", ".env.docker",
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "devpilot"
        ]
    )

    passed = 0
    failed = 0

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            print("Connected to Docker MCP Server!")

            tools = await session.list_tools()

            print(f"Registered tools: {len(tools.tools)}")

            for tool_name, arguments in TEST_CASES:

                try:
                    result = await session.call_tool(
                        tool_name,
                        arguments=arguments
                    )

                    if result.isError:
                        print(f"FAILED: {tool_name}")
                        print(result.content[0].text)
                        failed += 1
                    else:
                        print(f"PASSED: {tool_name}")
                        passed += 1

                except Exception as exc:
                    print(f"FAILED: {tool_name}")
                    print(type(exc).__name__)
                    failed += 1

    print("\n----- DOCKER TEST SUMMARY -----")
    print(f"Total Tests: {len(TEST_CASES)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
