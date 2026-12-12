
from app.rag.document_loader import load_documents

def test_load_txt_document(tmp_path):

    # Arrange
    file_path = tmp_path / "tokyo.txt"

    file_path.write_text(
        "Tokyo is a popular travel destination.",
        encoding="utf-8"
    )

    # Act
    documents = load_documents(tmp_path)

    # Assert
    assert len(documents) == 1

    assert (
        documents[0].page_content
        == "Tokyo is a popular travel destination."
    )

    assert documents[0].metadata["city"] == "Tokyo"

    assert documents[0].metadata["file_type"] == "txt"


def test_load_multiple_documents(tmp_path):

    # Arrange
    (tmp_path / "tokyo.txt").write_text(
        "Tokyo travel information.",
        encoding="utf-8"
    )

    (tmp_path / "paris.md").write_text(
        "Paris travel information.",
        encoding="utf-8"
    )

    # Act
    documents = load_documents(tmp_path)

    # Assert
    assert len(documents) == 2


def test_empty_directory(tmp_path):

    documents = load_documents(tmp_path)

    assert documents == []


def test_missing_directory(tmp_path):

    missing_path = tmp_path / "missing"

    try:
        load_documents(missing_path)
        assert False, "Expected FileNotFoundError"

    except FileNotFoundError:
        pass
