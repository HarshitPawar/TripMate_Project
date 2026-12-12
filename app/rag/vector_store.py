
import hashlib
import json
import logging

from langchain_core.documents import Document
from langchain_chroma import Chroma

from app.config.settings import (
    CHROMA_DB_PATH,
    COLLECTION_NAME,
)
from app.rag.embedding_service import GeminiEmbeddings

logger = logging.getLogger(__name__)


def get_vector_store(
    embedding_service=None,
) -> Chroma:
    """
    Create or connect to the persistent ChromaDB collection.
    """

    if embedding_service is None:
        embedding_service = GeminiEmbeddings()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_service,
        persist_directory=str(CHROMA_DB_PATH),
        collection_metadata={"hnsw:space": "cosine"},
    )

    return vector_store


def generate_chunk_id(document: Document) -> str:
    """
    Generate a stable ID using source, page, chunk index,
    and content.
    """

    identity = {
        "source": document.metadata.get("source"),
        "page": document.metadata.get("page"),
        "chunk_index": document.metadata.get("chunk_index"),
        "content": document.page_content,
    }

    serialized = json.dumps(
        identity,
        sort_keys=True,
        ensure_ascii=False,
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def index_documents(
    documents: list[Document],
    vector_store=None,
) -> int:
    """
    Generate embeddings and store documents in ChromaDB.

    Returns the number of indexed documents.
    """

    if not documents:
        logger.warning("No documents received for indexing.")
        return 0

    if vector_store is None:
        vector_store = get_vector_store()

    ids = [
        generate_chunk_id(document)
        for document in documents
    ]

    try:
        vector_store.add_documents(
            documents=documents,
            ids=ids,
        )

        logger.info(
            "Indexed %d document chunks in ChromaDB.",
            len(documents),
        )

        return len(documents)

    except Exception as error:
        logger.exception("Failed to index documents in ChromaDB.")

        raise RuntimeError(
            "Unable to index documents in ChromaDB."
        ) from error


def search_similar_documents(
    query: str,
    k: int = 4,
    city: str | None = None,
    vector_store=None,
) -> list[Document]:
    """
    Search ChromaDB using semantic similarity.

    Optionally restrict results to a particular city.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if k <= 0:
        raise ValueError("k must be greater than zero.")

    if vector_store is None:
        vector_store = get_vector_store()

    search_filter = None

    if city:
        search_filter = {"city": city}

    try:
        results = vector_store.similarity_search(
            query=query,
            k=k,
            filter=search_filter,
        )

        logger.info(
            "Retrieved %d chunks for query: %s",
            len(results),
            query,
        )

        return results

    except Exception as error:
        logger.exception("ChromaDB similarity search failed.")

        raise RuntimeError(
            "Unable to search the ChromaDB vector store."
        ) from error


def get_collection_count(
    vector_store=None,
) -> int:
    """
    Return the number of stored chunks.
    """

    if vector_store is None:
        vector_store = get_vector_store()

    return vector_store._collection.count()
