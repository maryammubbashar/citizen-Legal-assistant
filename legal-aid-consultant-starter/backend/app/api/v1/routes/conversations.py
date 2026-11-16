from uuid import UUID

from fastapi import APIRouter, Query, Request

from app.api.deps import CurrentUser, DatabaseSession
from app.core.rate_limit import limiter
from app.schemas.conversations import (
    CategoryOverride,
    ConversationCreate,
    ConversationOut,
    ConversationPage,
    FeedbackCreate,
    FeedbackOut,
    MessagePage,
)
from app.services.conversations import ConversationService

router = APIRouter()


@router.get("/conversations", response_model=ConversationPage)
async def list_conversations(
    user_id: CurrentUser,
    session: DatabaseSession,
    limit: int = Query(default=20, ge=1, le=50),
    cursor: str | None = Query(default=None, max_length=256),
) -> ConversationPage:
    items, next_cursor = await ConversationService.list(
        session,
        user_id,
        limit,
        cursor,
    )
    return ConversationPage(items=items, next_cursor=next_cursor)


@router.post("/conversations", response_model=ConversationOut, status_code=201)
@limiter.limit("20/minute")
async def create_conversation(
    request: Request,
    payload: ConversationCreate,
    user_id: CurrentUser,
    session: DatabaseSession,
) -> ConversationOut:
    return await ConversationService.create(session, user_id, payload)


@router.patch(
    "/conversations/{conversation_id}/category",
    response_model=ConversationOut,
)
@limiter.limit("20/minute")
async def override_conversation_category(
    request: Request,
    conversation_id: UUID,
    payload: CategoryOverride,
    user_id: CurrentUser,
    session: DatabaseSession,
) -> ConversationOut:
    return await ConversationService.override_category(
        session,
        user_id,
        conversation_id,
        payload.category_slug,
    )


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=MessagePage,
)
async def list_messages(
    conversation_id: UUID,
    user_id: CurrentUser,
    session: DatabaseSession,
    limit: int = Query(default=50, ge=1, le=100),
    cursor: str | None = Query(default=None, max_length=256),
) -> MessagePage:
    items, next_cursor = await ConversationService.list_messages(
        session,
        user_id,
        conversation_id,
        limit,
        cursor,
    )
    return MessagePage(items=items, next_cursor=next_cursor)


@router.post("/feedback", response_model=FeedbackOut, status_code=201)
@limiter.limit("20/minute")
async def create_feedback(
    request: Request,
    payload: FeedbackCreate,
    user_id: CurrentUser,
    session: DatabaseSession,
) -> FeedbackOut:
    return await ConversationService.create_feedback(
        session,
        user_id,
        payload.message_id,
        payload.helpful,
        payload.comment,
    )
