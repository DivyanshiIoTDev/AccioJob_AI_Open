from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from app.agent.llm import LLMService
from app.api import router
from app.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    llm = LLMService(get_settings())
    app.state.llm = llm
    try:
        yield
    finally:
        await llm.close()


app = FastAPI(title="Twiggy Genie API", lifespan=lifespan)
app.include_router(router)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}