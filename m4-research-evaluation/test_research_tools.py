
from research_tools import (
    search_arxiv,
    search_tavily,
    search_wikipedia
)

query = "Large Language Models"

print("\n========== ARXIV RESULTS ==========")
print(search_arxiv(query, max_results=2))

print("\n========== TAVILY RESULTS ==========")
print(search_tavily(query, max_results=2))

print("\n========== WIKIPEDIA RESULTS ==========")
print(search_wikipedia(query))
