from fastapi.testclient import TestClient

from app.agent.llm import GenerationResult, LLMService
from app.config import Settings
from app.main import app


def test_chat_returns_the_configured_model_result(monkeypatch) -> None:
    async def fake_generate(
        self: LLMService, query: str
    ) -> GenerationResult:
        return GenerationResult(
            provider="gemini",
            model="test-model",
            answer=f"Answer: {query}",
        )

    monkeypatch.setattr("app.main.get_settings", lambda: Settings())
    monkeypatch.setattr(LLMService, "generate", fake_generate)

    with TestClient(app) as client:
        response = client.post("/api/chat", json={"query": "Find vegetarian food"})

    assert response.status_code == 200
    assert response.json() == {
        "query": "Find vegetarian food",
        "provider": "gemini",
        "model": "test-model",
        "answer": "Answer: Find vegetarian food",
    }


def test_chat_rejects_an_oversized_query() -> None:
    with TestClient(app) as client:
        response = client.post("/api/chat", json={"query": "x" * 4001})

    assert response.status_code == 422
