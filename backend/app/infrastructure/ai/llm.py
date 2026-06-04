"""OpenAI LLM integration for text generation."""

import logging

from openai import AsyncOpenAI

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with OpenAI Chat Completions."""

    def __init__(self) -> None:
        settings = get_settings()
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str = "gpt-4o-mini",
        temperature: float = 0.0,
    ) -> str:
        """Generate a response using the provided prompts."""
        if not get_settings().openai_api_key:
            logger.warning("OpenAI API key not set. Returning mock response.")
            return "This is a mocked LLM response because the API key is missing."

        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"Failed to generate LLM response: {e}")
            raise


def get_llm_service() -> LLMService:
    """Return an instance of the LLMService."""
    return LLMService()
