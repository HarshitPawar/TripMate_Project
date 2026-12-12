
from collections import Counter
from pathlib import Path

from app.rag.document_loader import load_documents
from app.rag.text_chunker import split_documents

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Actual PDF data directory
DATA_DIR = BASE_DIR /"app" / "data" / "destination_guides"


def main():
    print("\n========== TRIPMATE RAG PIPELINE ==========\n")

    print(f"Reading files from: {DATA_DIR}")

    # STEP 1: Load documents
    documents = load_documents(DATA_DIR)

    if not documents:
        print("\nNo documents were loaded.")
        print("Check your PDF files and their extracted text.")
        return

    print(f"\nLoaded document records: {len(documents)}")

    # Count unique source files
    source_files = {
        document.metadata.get("source")
        for document in documents
    }

    print(f"Unique source files: {len(source_files)}")

    print("\nSource files:")
    for source in sorted(source_files):
        print(f" - {source}")

    # STEP 2: Display extracted text
    print("\n========== EXTRACTED TEXT ==========")

    for index, document in enumerate(documents[:3]):
        print(f"\nDocument record: {index + 1}")
        print(f"Metadata: {document.metadata}")
        print(f"Extracted text: {document.page_content[:300]}")

    # STEP 3: Chunk documents
    chunks = split_documents(
        documents,
        chunk_size=700,
        chunk_overlap=100,
    )

    print("\n========== CHUNKING RESULTS ==========")

    print(f"Total document records: {len(documents)}")
    print(f"Total chunks generated: {len(chunks)}")

    # Count chunks per source file
    chunk_counts = Counter(
        chunk.metadata.get("source", "Unknown")
        for chunk in chunks
    )

    print("\nChunks per PDF/source:")
    for source, count in chunk_counts.items():
        print(f" - {source}: {count} chunks")

    # STEP 4: Display sample chunks
    print("\n========== SAMPLE CHUNKS ==========")

    for index, chunk in enumerate(chunks[:5]):
        print(f"\nChunk: {index + 1}")
        print(f"Length: {len(chunk.page_content)} characters")
        print(f"Metadata: {chunk.metadata}")
        print(f"Content: {chunk.page_content[:250]}")

    print("\n========== PIPELINE COMPLETED ==========")


if __name__ == "__main__":
    main()
