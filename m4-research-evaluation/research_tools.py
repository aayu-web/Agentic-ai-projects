
import os
import arxiv
import wikipedia

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()


tavily_client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)



def search_arxiv(query: str, max_results: int = 5):
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance
    )

    client = arxiv.Client()

    results = []

    for paper in client.results(search):
        results.append({
            "title": paper.title,
            "authors": [author.name for author in paper.authors],
            "summary": paper.summary,
            "url": paper.entry_id,
            "published": str(paper.published)
        })

    return results



def search_tavily(query: str, max_results: int = 5):
    response = tavily_client.search(
        query=query,
        max_results=max_results
    )

    results = []

    for item in response.get("results", []):
        results.append({
            "title": item.get("title"),
            "content": item.get("content"),
            "url": item.get("url"),
            "score": item.get("score")
        })

    return results



def search_wikipedia(query: str):
    try:
        page = wikipedia.page(
            query,
            auto_suggest=True
        )

        return {
            "title": page.title,
            "summary": wikipedia.summary(query, sentences=5),
            "url": page.url
        }

    except wikipedia.exceptions.DisambiguationError as error:
        return {
            "error": "Multiple Wikipedia pages found",
            "suggestions": error.options[:5]
        }

    except wikipedia.exceptions.PageError:
        return {
            "error": "No Wikipedia page found for this query"
        }

    except Exception as error:
        return {
            "error": str(error)
        }
