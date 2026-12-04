
import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.api.deps import CurrentUser
from app.core.rate_limit import limiter
from app.schemas.conversations import ChatRequest
from app.services.chat import ChatService
from app.services.chroma_retriever import ChromaHybridRetriever
from app.services.errors import ServiceError
from app.services.llm.base import LLMProvider

router = APIRouter()


def encode_event(event: str, data: dict[str, object]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/chat")
@limiter.limit("12/minute")
async def stream_chat(
    request: Request,
    payload: ChatRequest,
    user_id: CurrentUser,
) -> StreamingResponse:
    session_factory: async_sessionmaker[AsyncSession] | None = (
        request.app.state.session_factory
    )
    provider: LLMProvider | None = request.app.state.llm_provider

    if session_factory is None:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "database_unavailable",
                "message": "Database access is not configured.",
            },
        )

    if provider is None:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "llm_unavailable",
                "message": "The language service is not configured.",
            },
        )

    service = ChatService(
        session_factory,
        provider,
        request.app.state.settings.category_confidence_threshold,
        retriever=ChromaHybridRetriever(),
    )

    try:
        context = await service.prepare(user_id, payload)
    except ServiceError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc

    async def events() -> AsyncIterator[str]:
        async for event in service.stream(context):
            yield encode_event(str(event["event"]), event["data"])

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        },
    )
