
import logging

from langchain_core.documents import Document

from app.rag.vector_store import (
    get_vector_store,
    search_similar_documents,
)

logger = logging.getLogger(__name__)

DEFAULT_TOP_K = 4


def retrieve_documents(
    query: str,
    k: int = DEFAULT_TOP_K,
    city: str | None = None,
    vector_store=None,
) -> list[Document]:
    """
    Retrieve relevant destination-guide documents from ChromaDB.

    Args:
        query: User's natural-language question.
        k: Maximum number of relevant chunks.
        city: Optional city filter.
        vector_store: Optional injected vector store for testing.

    Returns:
        A list of relevant LangChain Document objects.
    """

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if k <= 0:
        raise ValueError("k must be greater than zero.")

    if city is not None and not city.strip():
        raise ValueError("City filter cannot be empty.")

    if vector_store is None:
        vector_store = get_vector_store()

    logger.info(
        "Retrieving destination information. Query=%s, city=%s, top_k=%d",
        query,
        city,
        k,
    )

    results = search_similar_documents(
        query=query.strip(),
        k=k,
        city=city.strip() if city else None,
        vector_store=vector_store,
    )

    logger.info("Retrieved %d destination chunks.", len(results))

    return results
