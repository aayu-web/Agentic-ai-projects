
import asyncio
import json
import os
import sys
from pathlib import Path
from contextlib import AsyncExitStack

from dotenv import load_dotenv
from groq import Groq

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

project_root = Path(__file__).resolve().parents[2]

research_server_path = (
    project_root / "server" / "server" / "mcp_server.py"
)

workspace_path = project_root / "mcp_workspace"


# ==========================================
# 2. LOAD ENVIRONMENT VARIABLES
# ==========================================

env_path = next(
    (
        folder / ".env"
        for folder in Path(__file__).resolve().parents
        if (folder / ".env").is_file()
    ),
    None
)

if env_path is None:
    raise FileNotFoundError(
        "Could not find .env file. Please check its location."
    )

load_dotenv(env_path, override=True)

groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError(
        f"GROQ_API_KEY missing in {env_path}"
    )

print("Environment variables loaded successfully!")

client = Groq(api_key=groq_api_key)

MODEL = "openai/gpt-oss-120b"


# ==========================================
# 3. MCP SERVER CONFIGURATION
# ==========================================

if not research_server_path.is_file():
    raise FileNotFoundError(
        f"Research server not found: {research_server_path}"
    )

if not workspace_path.is_dir():
    raise FileNotFoundError(
        f"Workspace directory not found: {workspace_path}"
    )


servers = {
    "research": StdioServerParameters(
        command=sys.executable,
        args=[str(research_server_path)],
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
            str(workspace_path)
        ],
        env=os.environ.copy()
    )
}


# ==========================================
# 4. MAIN AGENT
# ==========================================

async def main():

    async with AsyncExitStack() as stack:

        sessions = {}
        tool_mapping = {}
        groq_tools = []

        # ----------------------------------
        # CONNECT TO ALL MCP SERVERS
        # ----------------------------------

        for server_name, server_params in servers.items():

            print(f"\nConnecting to {server_name} server...")

            try:
                read, write = await stack.enter_async_context(
                    stdio_client(server_params)
                )

                session = await stack.enter_async_context(
                    ClientSession(read, write)
                )

                await session.initialize()

                sessions[server_name] = session

                print(f"{server_name} server connected!")

            except Exception as error:

                print(f"\nFailed to connect to {server_name} server.")
                print(f"Error: {repr(error)}")

                raise

        # ----------------------------------
        # DISCOVER TOOLS FROM EACH SERVER
        # ----------------------------------

        print("\n========== DISCOVERING MCP TOOLS ==========")

        for server_name, session in sessions.items():

            response = await session.list_tools()

            for tool in response.tools:

                unique_name = f"{server_name}__{tool.name}"

                tool_mapping[unique_name] = {
                    "server": server_name,
                    "original_name": tool.name
                }

                groq_tools.append({
                    "type": "function",
                    "function": {
                        "name": unique_name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema
                    }
                })

                print(f"Registered: {unique_name}")

        print(f"\nTotal tools available: {len(groq_tools)}")

        # ----------------------------------
        # GET USER QUESTION
        # ----------------------------------

        question = input(
            "\nAsk your research assistant: "
        ).strip()

        if not question:
            print("Please enter a question.")
            return

        messages = [
            {
                "role": "system",
                "content": (
                    "You are an intelligent research assistant. "
                    "You can use Wikipedia, web search, and filesystem tools. "
                    "Choose appropriate tools based on the user's question. "
                    "Use filesystem tools only to inspect files in the "
                    "allowed workspace. The filesystem is read-only. "
                    "Never claim a tool was used unless it was actually "
                    "executed. After receiving tool results, provide "
                    "a clear and useful answer."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ]

        # ----------------------------------
        # GROQ TOOL-CALLING LOOP
        # ----------------------------------

        for iteration in range(8):

            print("\nThinking...")

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=groq_tools,
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

            # No more tool calls: show final answer

            if not assistant_message.tool_calls:

                print("\n========== FINAL RESPONSE ==========\n")
                print(assistant_message.content or "No response generated.")
                break

            messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            # ----------------------------------
            # EXECUTE REQUESTED TOOLS
            # ----------------------------------

            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name.split("<|", 1)[0].strip()

                try:
                    arguments = json.loads(
                        tool_call.function.arguments or "{}"
                    )
                except json.JSONDecodeError:
                    arguments = {}

                print(f"\nCalling tool: {tool_name}")
                print(f"Arguments: {arguments}")

                tool_info = tool_mapping.get(tool_name)

                if tool_info is None:

                    tool_result = f"Unknown tool: {tool_name}"

                else:

                    server_name = tool_info["server"]
                    original_name = tool_info["original_name"]

                    session = sessions[server_name]

                    try:

                        result = await session.call_tool(
                            original_name,
                            arguments=arguments
                        )

                        tool_result = "\n".join(
                            content.text
                            for content in result.content
                            if content.type == "text"
                        )

                        if result.isError:
                            tool_result = (
                                "Tool execution returned an error: "
                                + tool_result
                            )

                        if not tool_result:
                            tool_result = "Tool returned no text content."

                    except Exception as error:

                        tool_result = (
                            f"Tool execution failed: {str(error)}"
                        )

                print(f"\nTool result:\n{tool_result[:1000]}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result
                })

        else:

            print("\nMaximum tool-call iterations reached.")


# ==========================================
# 5. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nChatbot stopped.")

    except Exception as error:
        print(f"\nApplication failed: {repr(error)}")
