from dataclasses import dataclass

from google import genai
from groq import AsyncGroq

from app.config import Settings


class LLMConfigurationError(RuntimeError):
    pass


class LLMResponseError(RuntimeError):
    pass


@dataclass(frozen=True)
class GenerationResult:
    provider: str
    model: str
    answer: str


class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._groq = (
            AsyncGroq(api_key=settings.groq_api_key)
            if settings.groq_api_key
            else None
        )
        self._gemini = (
            genai.Client(api_key=settings.gemini_api_key)
            if settings.gemini_api_key
            else None
        )

    async def generate(self, query: str) -> GenerationResult:
        if self.settings.llm_provider == "groq":
            if self._groq is None:
                raise LLMConfigurationError(
                    "GROQ_API_KEY is required when LLM_PROVIDER=groq"
                )
            response = await self._groq.chat.completions.create(
                model=self.settings.groq_model,
                messages=[{"role": "user", "content": query}],
            )
            if not response.choices:
                raise LLMResponseError("Groq returned an empty response")
            answer = response.choices[0].message.content
            if not answer:
                raise LLMResponseError("Groq returned an empty response")
            return GenerationResult(
                provider="groq",
                model=self.settings.groq_model,
                answer=answer,
            )

        if self._gemini is None:
            raise LLMConfigurationError(
                "GEMINI_API_KEY is required when LLM_PROVIDER=gemini"
            )
        response = await self._gemini.aio.models.generate_content(
            model=self.settings.gemini_model,
            contents=query,
        )
        answer = response.text
        if not answer:
            raise LLMResponseError("Gemini returned an empty response")
        return GenerationResult(
            provider="gemini",
            model=self.settings.gemini_model,
            answer=answer,
        )

    async def close(self) -> None:
        if self._groq is not None:
            await self._groq.close()
        if self._gemini is not None:
            await self._gemini.aio.aclose()
