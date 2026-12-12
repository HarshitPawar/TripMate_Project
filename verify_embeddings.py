
from pathlib import Path

from app.rag.document_loader import load_documents
from app.rag.text_chunker import split_documents
from app.rag.embedding_service import GeminiEmbeddings


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "app" / "data" / "destination_guides"


def main():
    print("\n========== TRIPMATE EMBEDDING TEST ==========")

    # Step 1: Load destination PDFs
    documents = load_documents(DATA_DIR)

    print(f"\nLoaded document records: {len(documents)}")

    # Step 2: Split documents into chunks
    chunks = split_documents(
        documents,
        chunk_size=700,
        chunk_overlap=100,
    )

    print(f"Total chunks: {len(chunks)}")

    if not chunks:
        print("No chunks available for embedding.")
        return

    # Step 3: Initialize Gemini embedding service
    embedding_service = GeminiEmbeddings()

    # Step 4: Embed a small sample first
    sample_chunks = chunks[:3]

    texts = [
        chunk.page_content
        for chunk in sample_chunks
    ]

    vectors = embedding_service.embed_documents(texts)

    # Step 5: Verify output
    print("\n========== EMBEDDING RESULTS ==========")

    print(f"Chunks embedded: {len(vectors)}")

    for index, (chunk, vector) in enumerate(
        zip(sample_chunks, vectors)
    ):
        magnitude = sum(value ** 2 for value in vector) ** 0.5

        print(f"\nChunk: {index}")
        print(f"City: {chunk.metadata.get('city')}")
        print(f"Source: {chunk.metadata.get('source')}")
        print(f"Vector dimensions: {len(vector)}")
        print(f"Vector magnitude: {magnitude:.6f}")
        print(f"First 5 values: {vector[:5]}")

    print("\n========== EMBEDDING TEST COMPLETED ==========")


if __name__ == "__main__":
    main()
