
from types import SimpleNamespace

import pytest

from app.rag.embedding_service import GeminiEmbeddings


class FakeModels:
    def __init__(self):
        self.calls = []

    def embed_content(self, model, contents, config):
        self.calls.append({
            "model": model,
            "contents": contents,
            "config": config,
        })

        return SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=[3.0, 4.0])
                for _ in contents
            ]
        )


class FakeClient:
    def __init__(self):
        self.models = FakeModels()


@pytest.fixture
def embedding_service():
    fake_client = FakeClient()

    service = GeminiEmbeddings(
        model="gemini-embedding-001",
        output_dimension=2,
        batch_size=2,
        client=fake_client,
    )

    return service, fake_client


def test_embed_documents_returns_normalized_vectors(embedding_service):
    service, _ = embedding_service

    vectors = service.embed_documents([
        "Tokyo has an extensive metro network.",
        "Paris is famous for its museums.",
    ])

    assert len(vectors) == 2
    assert len(vectors[0]) == 2

    # [3, 4] normalized becomes [0.6, 0.8].
    assert vectors[0] == pytest.approx([0.6, 0.8])

    magnitude = sum(value ** 2 for value in vectors[0]) ** 0.5
    assert magnitude == pytest.approx(1.0)


def test_document_embedding_uses_correct_task_type(embedding_service):
    service, fake_client = embedding_service

    service.embed_documents(["Tokyo travel guide"])

    config = fake_client.models.calls[0]["config"]

    assert config.task_type == "RETRIEVAL_DOCUMENT"


def test_query_embedding_uses_correct_task_type(embedding_service):
    service, fake_client = embedding_service

    vector = service.embed_query("What is the transport in Tokyo?")

    config = fake_client.models.calls[0]["config"]

    assert config.task_type == "RETRIEVAL_QUERY"
    assert len(vector) == 2


def test_multiple_batches(embedding_service):
    service, fake_client = embedding_service

    texts = [
        "Tokyo travel",
        "Paris travel",
        "London travel",
        "Singapore travel",
        "Delhi travel",
    ]

    vectors = service.embed_documents(texts)

    # Batch size is 2, so 5 inputs require 3 API calls.
    assert len(fake_client.models.calls) == 3
    assert len(vectors) == 5


def test_empty_input(embedding_service):
    service, fake_client = embedding_service

    vectors = service.embed_documents([])

    assert vectors == []
    assert len(fake_client.models.calls) == 0


def test_blank_text_is_rejected(embedding_service):
    service, _ = embedding_service

    with pytest.raises(ValueError):
        service.embed_documents(["Tokyo", "   "])
