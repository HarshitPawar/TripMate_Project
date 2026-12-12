
import logging
import math

from google import genai
from google.genai import types
from langchain_core.embeddings import Embeddings

from app.config.settings import (
    GOOGLE_API_KEY,
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION,
)

logger = logging.getLogger(__name__)


class GeminiEmbeddings(Embeddings):
    """
    Gemini embedding implementation compatible with LangChain.

    Document chunks use RETRIEVAL_DOCUMENT.
    User questions use RETRIEVAL_QUERY.
    """

    def __init__(
        self,
        model: str = EMBEDDING_MODEL,
        output_dimension: int = EMBEDDING_DIMENSION,
        batch_size: int = 32,
        client=None,
    ):
        if output_dimension <= 0:
            raise ValueError("output_dimension must be positive.")

        if batch_size <= 0:
            raise ValueError("batch_size must be positive.")

        self.model = model
        self.output_dimension = output_dimension
        self.batch_size = batch_size

        # Client injection makes the service easy to unit test.
        if client is not None:
            self.client = client
        else:
            if not GOOGLE_API_KEY:
                raise ValueError(
                    "GOOGLE_API_KEY is missing from your .env file."
                )

            self.client = genai.Client(api_key=GOOGLE_API_KEY)

    @staticmethod
    def _normalize_vector(values: list[float]) -> list[float]:
        """
        Normalize a vector to unit length.

        Gemini Embedding 001 requires manual normalization
        when using reduced dimensions such as 768.
        """

        magnitude = math.sqrt(sum(value * value for value in values))

        if magnitude == 0:
            raise ValueError("Gemini returned a zero-length vector.")

        return [float(value / magnitude) for value in values]

    def _embed_batch(
        self,
        texts: list[str],
        task_type: str,
    ) -> list[list[float]]:

        response = self.client.models.embed_content(
            model=self.model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=self.output_dimension,
            ),
        )

        response_embeddings = response.embeddings or []

        if len(response_embeddings) != len(texts):
            raise RuntimeError(
                "Gemini returned an unexpected number of embeddings. "
                f"Expected {len(texts)}, "
                f"received {len(response_embeddings)}."
            )

        vectors = []

        for embedding in response_embeddings:
            values = embedding.values

            if values is None:
                raise RuntimeError(
                    "Gemini returned an embedding without vector values."
                )

            if len(values) != self.output_dimension:
                raise RuntimeError(
                    f"Expected {self.output_dimension} dimensions, "
                    f"received {len(values)}."
                )

            vectors.append(self._normalize_vector(values))

        return vectors

    def _embed_texts(
        self,
        texts: list[str],
        task_type: str,
    ) -> list[list[float]]:

        if not texts:
            return []

        if any(not text.strip() for text in texts):
            raise ValueError("Embedding input cannot contain empty text.")

        all_vectors = []

        # Process large collections in smaller API batches.
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start:start + self.batch_size]

            logger.info(
                "Generating embeddings for batch starting at index %d",
                start,
            )

            try:
                batch_vectors = self._embed_batch(
                    texts=batch,
                    task_type=task_type,
                )
            except Exception as error:
                logger.exception("Gemini embedding request failed.")
                raise RuntimeError(
                    f"Failed to generate embeddings for batch "
                    f"starting at index {start}."
                ) from error

            all_vectors.extend(batch_vectors)

        return all_vectors

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """
        Generate embeddings for destination-guide chunks.
        """

        return self._embed_texts(
            texts=texts,
            task_type="RETRIEVAL_DOCUMENT",
        )

    def embed_query(
        self,
        text: str,
    ) -> list[float]:
        """
        Generate an embedding for a user's search question.
        """

        vectors = self._embed_texts(
            texts=[text],
            task_type="RETRIEVAL_QUERY",
        )

        return vectors[0]
