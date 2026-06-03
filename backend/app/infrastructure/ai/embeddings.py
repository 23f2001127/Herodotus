"""OpenAI Embedding integration."""

import logging

from openai import AsyncOpenAI

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for interacting with OpenAI Embeddings API."""

    def __init__(self) -> None:
        settings = get_settings()
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = "text-embedding-3-small"
        self.dimensions = 1536

    async def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts."""
        if not texts:
            return []

        if not get_settings().openai_api_key:
            logger.warning("OpenAI API key not set. Returning mock embeddings.")
            return [[0.0] * self.dimensions for _ in texts]

        try:
            response = await self.client.embeddings.create(input=texts, model=self.model)
            return [data.embedding for data in response.data]
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {e}")
            raise


def get_embedding_service() -> EmbeddingService:
    """Return an instance of the EmbeddingService."""
    return EmbeddingService()
