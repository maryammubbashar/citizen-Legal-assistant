from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories import (
    CategoryRepository,
    ConversationRepository,
    FeedbackRepository,
    MessageRepository,
    ProfileRepository,
)
from app.models import Conversation, Feedback, Message
from app.schemas.conversations import ConversationCreate
from app.services.errors import ServiceError


class ConversationService:
    @staticmethod
    async def create(
        session: AsyncSession,
        user_id: UUID,
        payload: ConversationCreate,
    ) -> Conversation:
        if payload.category_slug:
            category = await CategoryRepository.get(session, payload.category_slug)
            if category is None or not category.is_active:
                raise ServiceError(
                    422, "invalid_category", "Choose a valid legal category."
                )

        await ProfileRepository.set_language(session, user_id, payload.language)
        return await ConversationRepository.create(
            session,
            user_id,
            payload.category_slug,
            payload.language,
        )

    @staticmethod
    async def list(
        session: AsyncSession,
        user_id: UUID,
        limit: int,
        cursor: str | None,
    ) -> tuple[list[Conversation], str | None]:
        try:
            return await ConversationRepository.list_owned(
                session,
                user_id,
                limit,
                cursor,
            )
        except ValueError as exc:
            raise ServiceError(
                422, "invalid_cursor", "The pagination cursor is invalid."
            ) from exc

    @staticmethod
    async def list_messages(
        session: AsyncSession,
        user_id: UUID,
        conversation_id: UUID,
        limit: int,
        cursor: str | None,
    ) -> tuple[list[Message], str | None]:
        conversation = await ConversationRepository.get_owned(
            session,
            conversation_id,
            user_id,
        )
        if conversation is None:
            raise ServiceError(404, "conversation_not_found", "Conversation not found.")

        try:
            return await MessageRepository.list_after(
                session,
                conversation_id,
                limit,
                cursor,
            )
        except ValueError as exc:
            raise ServiceError(
                422, "invalid_cursor", "The pagination cursor is invalid."
            ) from exc

    @staticmethod
    async def create_feedback(
        session: AsyncSession,
        user_id: UUID,
        message_id: UUID,
        helpful: bool,
        comment: str | None,
    ) -> Feedback:
        message = await MessageRepository.get_assistant_owned(
            session,
            message_id,
            user_id,
        )
        if message is None:
            raise ServiceError(404, "message_not_found", "Assistant message not found.")

        return await FeedbackRepository.create(
            session,
            user_id,
            message_id,
            helpful,
            comment,
        )
