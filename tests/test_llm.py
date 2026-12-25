import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.agent.llm import LLMService
from app.config import Settings


def test_groq_provider_receives_query(monkeypatch) -> None:
    groq_client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(
                create=AsyncMock(
                    return_value=SimpleNamespace(
                        choices=[
                            SimpleNamespace(
                                message=SimpleNamespace(content="Groq answer")
                            )
                        ]
                    )
                )
            )
        ),
        close=AsyncMock(),
    )
    monkeypatch.setattr(
        "app.agent.llm.AsyncGroq", lambda api_key: groq_client
    )
    service = LLMService(
        Settings(llm_provider="groq", groq_api_key="test-key")
    )

    result = asyncio.run(service.generate("Find vegetarian food"))

    assert result.provider == "groq"
    assert result.answer == "Groq answer"
    groq_client.chat.completions.create.assert_awaited_once_with(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": "Find vegetarian food"}],
    )


def test_gemini_provider_receives_query(monkeypatch) -> None:
    generate_content = AsyncMock(
        return_value=SimpleNamespace(text="Gemini answer")
    )
    gemini_client = SimpleNamespace(
        aio=SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content),
            aclose=AsyncMock(),
        )
    )
    monkeypatch.setattr(
        "app.agent.llm.genai.Client", lambda api_key: gemini_client
    )
    service = LLMService(
        Settings(llm_provider="gemini", gemini_api_key="test-key")
    )

    result = asyncio.run(service.generate("Find vegetarian food"))

    assert result.provider == "gemini"
    assert result.answer == "Gemini answer"
    generate_content.assert_awaited_once_with(
        model="gemini-2.5-flash",
        contents="Find vegetarian food",
    )
