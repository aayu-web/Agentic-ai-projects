
import os
import json

from dotenv import load_dotenv
from groq import Groq

from research_tools import (
    search_arxiv,
    search_tavily,
    search_wikipedia
)

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-120b"

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_arxiv",
            "description": "Search academic research papers on Arxiv.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Research topic to search"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of papers"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_tavily",
            "description": "Search the internet for current information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Web search query"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_wikipedia",
            "description": "Find general background information on Wikipedia.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Topic to search"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

available_functions = {
    "search_arxiv": search_arxiv,
    "search_tavily": search_tavily,
    "search_wikipedia": search_wikipedia
}

def run_research_agent(user_query):

    messages = [
        {
            "role": "system",
            "content": """
            You are an intelligent AI research assistant.

            You can use Arxiv, Tavily and Wikipedia
            to research topics.

            Use the available tools whenever external
            information is required.

            Provide a clear, structured and informative
            final response based on the research results.
            """
        },
        {
            "role": "user",
            "content": user_query
        }
    ]

    while True:

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        response_message = response.choices[0].message

        messages.append(response_message)

        if not response_message.tool_calls:
            return response_message.content

        for tool_call in response_message.tool_calls:

            function_name = tool_call.function.name

            function_args = json.loads(
                tool_call.function.arguments
            )

            print(f"\nCalling tool: {function_name}")
            print(f"Arguments: {function_args}")

            function_to_call = available_functions[function_name]

            function_result = function_to_call(**function_args)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(function_result)
            })

if __name__ == "__main__":

    query = input("\nEnter your research question: ")

    print("\nResearching...\n")

    result = run_research_agent(query)

    print("\n========== FINAL RESEARCH REPORT ==========\n")

    print(result)
