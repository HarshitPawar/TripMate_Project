
import pytest

from langchain_core.documents import Document
from app.rag.text_chunker import split_documents


def test_split_document_into_multiple_chunks():
    text = "Tokyo is a popular destination. " * 100

    documents = [
        Document(
            page_content=text,
            metadata={"city": "Tokyo", "source": "tokyo.txt"},
        )
    ]

    chunks = split_documents(
        documents,
        chunk_size=200,
        chunk_overlap=30,
    )

    assert len(chunks) > 1

    for chunk in chunks:
        assert len(chunk.page_content) <= 200


def test_chunk_metadata_is_preserved():
    document = Document(
        page_content="Paris is famous for its museums. " * 50,
        metadata={
            "city": "Paris",
            "source": "paris.txt",
            "file_type": "txt",
        },
    )

    chunks = split_documents([document])

    assert len(chunks) > 0

    for chunk in chunks:
        assert chunk.metadata["city"] == "Paris"
        assert chunk.metadata["source"] == "paris.txt"
        assert chunk.metadata["file_type"] == "txt"
        assert "chunk_index" in chunk.metadata


def test_chunk_indexes_start_from_zero():
    document = Document(
        page_content="Travel information. " * 100,
        metadata={"city": "Tokyo"},
    )

    chunks = split_documents(
        [document],
        chunk_size=100,
        chunk_overlap=20,
    )

    assert chunks[0].metadata["chunk_index"] == 0

    for index, chunk in enumerate(chunks):
        assert chunk.metadata["chunk_index"] == index


def test_empty_document_list():
    chunks = split_documents([])

    assert chunks == []


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        split_documents([], chunk_size=0)


def test_invalid_chunk_overlap():
    with pytest.raises(ValueError):
        split_documents([], chunk_size=100, chunk_overlap=100)
