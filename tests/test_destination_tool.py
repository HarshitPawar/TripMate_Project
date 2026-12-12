
import pytest

from langchain_core.documents import Document

from app.tools import destination_tool


def test_destination_tool_returns_formatted_results(monkeypatch):

    documents = [
        Document(
            page_content="Tokyo has an extensive metro network.",
            metadata={
                "city": "Tokyo",
                "source": "tokyo.pdf",
                "page": 3,
            },
        )
    ]

    monkeypatch.setattr(
        destination_tool,
        "retrieve_documents",
        lambda query, k: documents,
    )

    results = destination_tool.search_destination_guide(
        "Tokyo transportation"
    )

    assert len(results) == 1
    assert "Tokyo" in results[0]
    assert "tokyo.pdf" in results[0]
    assert "Page: 3" in results[0]
    assert "metro network" in results[0]


def test_destination_tool_handles_no_results(monkeypatch):

    monkeypatch.setattr(
        destination_tool,
        "retrieve_documents",
        lambda query, k: [],
    )

    results = destination_tool.search_destination_guide(
        "Unknown destination"
    )

    assert len(results) == 1
    assert "No relevant information" in results[0]


def test_destination_tool_rejects_empty_query():

    with pytest.raises(ValueError):
        destination_tool.search_destination_guide("   ")
