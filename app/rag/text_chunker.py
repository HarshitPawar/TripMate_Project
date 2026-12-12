
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(
    documents: list[Document],
    chunk_size: int = 700,
    chunk_overlap: int = 100,
) -> list[Document]:
    """
    Split loaded documents into smaller chunks.

    Each resulting chunk retains the original document metadata
    and receives a chunk_index for identification.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0.")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    all_chunks = []

    for document in documents:
        # Split one document at a time so chunk indexes
        # start from zero for each original document.
        chunks = splitter.split_documents([document])

        for index, chunk in enumerate(chunks):
            chunk.metadata["chunk_index"] = index
            all_chunks.append(chunk)

    return all_chunks
