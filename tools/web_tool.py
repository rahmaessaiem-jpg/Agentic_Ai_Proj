from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_tavily import TavilySearch
import os

# Load environment variables
load_dotenv()

# Initialize Tavily
search = TavilySearch(
    max_results=3,
    topic="general",
    search_depth="advanced",
    include_answer=True
)


@tool
def search_web(query: str) -> str:
    """
    Search the web for recent and external information.

    Use this tool for recent scientific research,
    publications, and information not available
    in the local document collection.
    """

    try:
        results = search.invoke({"query": query})

        if not results:
            return "No relevant web results found."

        return str(results)

    except Exception as error:
        return f"Web search error: {error}"