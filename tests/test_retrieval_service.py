
import pytest

from langchain_core.documents import Document

from app.rag.retrieval_service import retrieve_documents


@pytest.fixture
def sample_documents():
    return [
        Document(
            page_content="Tokyo has an extensive metro network.",
            metadata={
                "city": "Tokyo",
                "source": "tokyo.pdf",
                "page": 3,
            },
        ),
        Document(
            page_content="Paris is famous for its museums.",
            metadata={
                "city": "Paris",
                "source": "paris.pdf",
                "page": 2,
            },
        ),
    ]


class FakeVectorStore:
    def __init__(self, documents):
        self.documents = documents
        self.last_query = None
        self.last_k = None
        self.last_filter = None

    def similarity_search(self, query, k, filter=None):
        self.last_query = query
        self.last_k = k
        self.last_filter = filter

        results = self.documents

        if filter:
            results = [
                document
                for document in results
                if all(
                    document.metadata.get(key) == value
                    for key, value in filter.items()
                )
            ]

        return results[:k]


def test_retrieve_documents(sample_documents):
    store = FakeVectorStore(sample_documents)

    results = retrieve_documents(
        query="Tokyo transportation",
        k=2,
        vector_store=store,
    )

    assert len(results) == 2
    assert store.last_query == "Tokyo transportation"
    assert store.last_k == 2


def test_retrieve_documents_with_city_filter(sample_documents):
    store = FakeVectorStore(sample_documents)

    results = retrieve_documents(
        query="Museums",
        city="Paris",
        vector_store=store,
    )

    assert len(results) == 1
    assert results[0].metadata["city"] == "Paris"
    assert store.last_filter == {"city": "Paris"}


def test_empty_query(sample_documents):
    store = FakeVectorStore(sample_documents)

    with pytest.raises(ValueError):
        retrieve_documents(
            query="",
            vector_store=store,
        )


def test_invalid_k(sample_documents):
    store = FakeVectorStore(sample_documents)

    with pytest.raises(ValueError):
        retrieve_documents(
            query="Tokyo travel",
            k=0,
            vector_store=store,
        )


def test_empty_city_filter(sample_documents):
    store = FakeVectorStore(sample_documents)

    with pytest.raises(ValueError):
        retrieve_documents(
            query="Tokyo travel",
            city=" ",
            vector_store=store,
        )


def test_no_matching_documents():
    store = FakeVectorStore([])

    results = retrieve_documents(
        query="Unknown destination",
        vector_store=store,
    )

    assert results == []
