
import logging

from app.rag.retrieval_service import retrieve_documents

logger = logging.getLogger(__name__)

TOP_K = 4


def search_destination_guide(query: str) -> list[str]:
    """
    Search destination guides and return relevant information.

    This function will later be exposed as a tool to the
    TripMate LangGraph agent.
    """

    if not query or not query.strip():
        raise ValueError("Please provide a destination-related question.")

    try:
        documents = retrieve_documents(
            query=query,
            k=TOP_K,
        )

        if not documents:
            logger.info("No destination information found for: %s", query)

            return [
                "No relevant information was found in the destination guides."
            ]

        results = []

        for index, document in enumerate(documents, start=1):

            metadata = document.metadata

            city = metadata.get("city", "Unknown")
            source = metadata.get("source", "Unknown")
            page = metadata.get("page", "N/A")

            formatted_result = (
                f"Result {index}\n"
                f"City: {city}\n"
                f"Source: {source}\n"
                f"Page: {page}\n"
                f"Information: {document.page_content}"
            )

            results.append(formatted_result)

        return results

    except ValueError:
        raise

    except Exception as error:
        logger.exception("Destination guide search failed.")

        raise RuntimeError(
            "Unable to search the destination guides."
        ) from error
