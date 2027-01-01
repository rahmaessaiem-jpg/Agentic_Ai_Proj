
from mcp.server.fastmcp import FastMCP

from retrieval import retrieve_top_k_chunks
import config

# Create MCP server
mcp = FastMCP("BrainFocus-Document-Server")


@mcp.tool()
def search_documents(query: str) -> str:
    """
    Search indexed scientific PDF documents about
    short-form videos, attention and memory.
    Returns relevant passages with document names and page numbers.
    """

    results = retrieve_top_k_chunks(
        query,
        top_k=2
    )

    if not results:
        return "No relevant information found in the documents."

    formatted_results = []

    for index, chunk in enumerate(results, start=1):

        text = chunk.get("text", chunk.get("content", ""))
        source = chunk.get(
            "source",
            chunk.get("filename", "Unknown document")
        )
        page = chunk.get("page", "Unknown page")
        score = chunk.get("score", 0)

        if score < config.MIN_SCORE:
            continue

        formatted_results.append(
            f"""
Result {index}
Source: {source}
Page: {page}
Similarity score: {score:.3f}

Content:
{text[:1200]}
"""
        )

    if not formatted_results:
        return "No sufficiently relevant information found."

    return "\n".join(formatted_results)


if __name__ == "__main__":
    mcp.run(transport="stdio")
