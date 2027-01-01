
from langchain_core.tools import tool

from retrieval import retrieve_top_k_chunks
import config


@tool
def search_documents(query: str) -> str:
    """
    Search the project's PDF documents for information
    relevant to the user's question.

    Use this tool for questions about information contained
    in the indexed research documents.
    """

    # Retrieve relevant document chunks
    results = retrieve_top_k_chunks(
        query,
        top_k=2
    )

    if not results:
        return "No relevant information found in the documents."

    formatted_results = []

    for i, chunk in enumerate(results, start=1):

        # Extract information from the chunk metadata
        text = chunk.get("text", chunk.get("content", ""))[:1200]

        source = chunk.get(
            "source",
            chunk.get("filename", "Unknown document")
        )

        page = chunk.get("page", "Unknown page")
        score = chunk.get("score", 0)

        # Ignore results below the minimum similarity score
        if score < config.MIN_SCORE:
            continue

        formatted_results.append(
            f"""
            Result {i}
            Source: {source}
            Page: {page}
            Similarity score: {score:.3f}

            Content:
            {text}
            """
        )

    if not formatted_results:
        return "No sufficiently relevant information found."

    return "\n".join(formatted_results)
