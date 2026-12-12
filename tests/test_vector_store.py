
import pytest

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_chroma import Chroma

from app.rag.vector_store import (
    get_vector_store,
    index_documents,
    search_similar_documents,
    get_collection_count,
)


class FakeEmbeddings(Embeddings):
    """
    Deterministic embeddings for testing.

    Tokyo-related text points in one direction.
    Paris-related text points in another.
    """

    def _embed(self, text):
        text = text.lower()

        if "tokyo" in text:
            return [1.0, 0.0, 0.0]

        if "paris" in text:
            return [0.0, 1.0, 0.0]

        return [0.0, 0.0, 1.0]

    def embed_documents(self, texts):
        return [self._embed(text) for text in texts]

    def embed_query(self, text):
        return self._embed(text)


@pytest.fixture
def vector_store(tmp_path):
    embeddings = FakeEmbeddings()

    return Chroma(
        collection_name="test_tripmate",
        embedding_function=embeddings,
        persist_directory=str(tmp_path / "chroma_test"),
        collection_metadata={"hnsw:space": "cosine"},
    )



@pytest.fixture
def sample_documents():
    return [
        Document(
            page_content="Tokyo has an extensive metro network.",
            metadata={
                "city": "Tokyo",
                "source": "tokyo.pdf",
                "page": 1,
                "chunk_index": 0,
            },
        ),
        Document(
            page_content="Paris is famous for its museums.",
            metadata={
                "city": "Paris",
                "source": "paris.pdf",
                "page": 1,
                "chunk_index": 0,
            },
        ),
    ]


def test_index_documents(vector_store, sample_documents):
    indexed = index_documents(
        sample_documents,
        vector_store=vector_store,
    )

    assert indexed == 2
    assert get_collection_count(vector_store) == 2


def test_search_similar_documents(vector_store, sample_documents):
    index_documents(sample_documents, vector_store)

    results = search_similar_documents(
        query="Tell me about Tokyo",
        k=1,
        vector_store=vector_store,
    )

    assert len(results) == 1
    assert results[0].metadata["city"] == "Tokyo"


def test_city_filter(vector_store, sample_documents):
    index_documents(sample_documents, vector_store)

    results = search_similar_documents(
        query="travel information",
        k=5,
        city="Paris",
        vector_store=vector_store,
    )

    assert len(results) == 1
    assert results[0].metadata["city"] == "Paris"


def test_empty_index(vector_store):
    indexed = index_documents(
        [],
        vector_store=vector_store,
    )

    assert indexed == 0
    assert get_collection_count(vector_store) == 0


def test_empty_search_query(vector_store):
    with pytest.raises(ValueError):
        search_similar_documents(
            query="",
            vector_store=vector_store,
        )


def test_deterministic_chunk_ids(sample_documents):
    from app.rag.vector_store import generate_chunk_id

    first_id = generate_chunk_id(sample_documents[0])
    second_id = generate_chunk_id(sample_documents[0])

    assert first_id == second_id

    assert first_id != generate_chunk_id(sample_documents[1])
