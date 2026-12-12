
from pathlib import Path

from app.rag.document_loader import load_documents
from app.rag.text_chunker import split_documents
from app.rag.embedding_service import GeminiEmbeddings
from app.rag.vector_store import (
    get_vector_store,
    index_documents,
    get_collection_count,
    search_similar_documents,
)


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "app" / "data" / "destination_guides"


def main():

    print("\n========== TRIPMATE KNOWLEDGE INDEXING ==========\n")

    # STEP 1: Load destination PDFs
    print("Step 1: Loading destination documents...")

    documents = load_documents(DATA_DIR)

    print(f"Loaded document records: {len(documents)}")

    if not documents:
        print("No documents found. Check your destination guide folder.")
        return

    # STEP 2: Chunk documents
    print("\nStep 2: Splitting documents into chunks...")

    chunks = split_documents(
        documents,
        chunk_size=700,
        chunk_overlap=100,
    )

    print(f"Generated chunks: {len(chunks)}")

    if not chunks:
        print("No chunks generated.")
        return

    # STEP 3: Initialize Gemini embeddings
    print("\nStep 3: Initializing Gemini Embeddings...")

    embedding_service = GeminiEmbeddings()

    # STEP 4: Connect to ChromaDB
    print("\nStep 4: Connecting to ChromaDB...")

    vector_store = get_vector_store(
        embedding_service=embedding_service
    )

    # STEP 5: Index chunks
    print("\nStep 5: Generating embeddings and indexing chunks...")

    indexed_count = index_documents(
        documents=chunks,
        vector_store=vector_store,
    )

    print(f"Chunks submitted for indexing: {indexed_count}")

    # STEP 6: Verify stored records
    total_count = get_collection_count(vector_store)

    print(f"\nTotal chunks in ChromaDB: {total_count}")

    # STEP 7: Perform a sample semantic search
    print("\nStep 7: Testing semantic search...")

    query = "What transportation options are available?"

    results = search_similar_documents(
        query=query,
        k=3,
        vector_store=vector_store,
    )

    print(f"\nSearch query: {query}")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")

        print(f"City: {result.metadata.get('city')}")
        print(f"Source: {result.metadata.get('source')}")
        print(f"Page: {result.metadata.get('page')}")

        print(f"Content: {result.page_content[:300]}")

    # STEP 8: Verify persistence by reopening the collection
    reopened_store = get_vector_store(
        embedding_service=embedding_service
    )

    print(
        "\nRecords after reopening ChromaDB:",
        get_collection_count(reopened_store),
    )

    print("\n========== INDEXING COMPLETED ==========")


if __name__ == "__main__":
    main()
