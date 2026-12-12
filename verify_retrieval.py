
from app.tools.destination_tool import search_destination_guide
from app.rag.vector_store import (
    get_vector_store,
    get_collection_count,
)


def main():

    print("\n========== TRIPMATE SEMANTIC RETRIEVAL ==========\n")

    # Check existing vector database
    vector_store = get_vector_store()

    total_chunks = get_collection_count(vector_store)

    print(f"Stored chunks in ChromaDB: {total_chunks}")

    if total_chunks == 0:
        print("\nChromaDB is empty.")
        print("Run index_destination_guides.py first.")
        return

    # Ask questions against your actual destination guides
    queries = [
        "What transportation options are available in Tokyo?",
        "What are the popular tourist attractions?",
        "What local customs should visitors know about?",
    ]

    for query in queries:

        print("\n" + "=" * 60)
        print(f"USER QUERY: {query}")
        print("=" * 60)

        results = search_destination_guide(query)

        for result in results:
            print("\n" + result)
            print("-" * 60)

    print("\n========== RETRIEVAL COMPLETED ==========")


if __name__ == "__main__":
    main()
