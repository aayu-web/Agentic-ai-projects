
from mcp.server.fastmcp import FastMCP
import wikipediaapi
from tavily import TavilyClient
from dotenv import load_dotenv
import os

load_dotenv()

mcp = FastMCP("Research Server")


wiki = wikipediaapi.Wikipedia(
    user_agent="MCPResearchBot/1.0",
    language="en"
)

tavily = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)


@mcp.tool()
def search_wikipedia(query: str) -> str:
    """Search Wikipedia for information about a topic."""

    page = wiki.page(query)

    if not page.exists():
        return f"No Wikipedia page found for {query}"

    return page.summary[:4000]


@mcp.tool()
def search_web(query: str) -> str:
    """Search the web for recent and relevant information."""

    response = tavily.search(
        query=query,
        max_results=5
    )

    results = response.get("results", [])

    if not results:
        return "No web search results found."

    formatted_results = []

    for result in results:
        formatted_results.append(
            f"Title: {result.get('title')}\n"
            f"URL: {result.get('url')}\n"
            f"Content: {result.get('content')}\n"
        )

    return "\n".join(formatted_results)


if __name__ == "__main__":
    mcp.run(transport="stdio")
