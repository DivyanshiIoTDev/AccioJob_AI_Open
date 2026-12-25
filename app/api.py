from fastapi import APIRouter, HTTPException, Request
from google.genai.errors import APIError as GeminiAPIError
from groq import APIError as GroqAPIError

from app.agent.llm import (
    LLMConfigurationError,
    LLMResponseError,
    LLMService,
)
from app.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    llm: LLMService = request.app.state.llm
    try:
        result = await llm.generate(payload.query)
    except LLMConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except LLMResponseError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except (GroqAPIError, GeminiAPIError) as exc:
        raise HTTPException(
            status_code=502,
            detail="The configured language model provider could not complete the request",
        ) from exc

    return ChatResponse(
        query=payload.query,
        provider=result.provider,
        model=result.model,
        answer=result.answer,
    )
