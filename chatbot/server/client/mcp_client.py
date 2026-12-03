import asyncio
import os
import sys
from pathlib import Path
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


project_root = Path(__file__).resolve().parents[2]

servers = {
    "research": StdioServerParameters(
        command=sys.executable,
        args=[str(project_root / "server" / "server" / "mcp_server.py")],
        env=os.environ.copy()
    ),

    "filesystem": StdioServerParameters(
        command="cmd",
        args=[
        "/c",
        "npx",
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "--read-only",
        str(project_root / "mcp_workspace")
    ],
        env=os.environ.copy()
    )
}


async def main():
    async with AsyncExitStack() as stack:

        sessions = {}

       
        for server_name, server_params in servers.items():

            print(f"\nConnecting to {server_name} server...")

            read, write = await stack.enter_async_context(
                stdio_client(server_params)
            )

            session = await stack.enter_async_context(
                ClientSession(read, write)
            )

            await session.initialize()

            sessions[server_name] = session

            print(f"Connected to {server_name} server!")

        
        print("\n========== AVAILABLE MCP TOOLS ==========")

        tool_mapping = {}

        for server_name, session in sessions.items():

            tools_response = await session.list_tools()

            print(f"\n{server_name.upper()} SERVER")

            for tool in tools_response.tools:

                unique_name = f"{server_name}__{tool.name}"

                tool_mapping[unique_name] = {
                    "server": server_name,
                    "original_name": tool.name,
                    "schema": tool.inputSchema
                }

                print(f"\nTool: {unique_name}")
                print(f"Description: {tool.description}")
                print(f"Input Schema: {tool.inputSchema}")

        print("\n=========================================")
        print("\nAll MCP servers connected successfully!")
        print("\n========== TESTING TOOL EXECUTION ==========")

        # Test 1: Wikipedia
        research_session = sessions["research"]

        result = await research_session.call_tool(
            "search_wikipedia",
            arguments={"query": "Artificial Intelligence"}
        )

        print("\nWikipedia Result:")
        for content in result.content:
            if content.type == "text":
                print(content.text[:500])

  
        filesystem_session = sessions["filesystem"]

        result = await filesystem_session.call_tool(
            "list_directory",
            arguments={"path": str(project_root / "mcp_workspace")}
        )

        print("\nFilesystem Result:")
        for content in result.content:
            if content.type == "text":
                print(content.text)


if __name__ == "__main__":
    asyncio.run(main())