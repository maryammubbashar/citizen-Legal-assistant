from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import and_, func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Conversation, Feedback, LegalCategory, Message, Profile
from app.services.pagination import decode_cursor, encode_cursor


class CategoryRepository:
    @staticmethod
    async def list_active(session: AsyncSession) -> list[LegalCategory]:
        result = await session.scalars(
            select(LegalCategory)
            .where(LegalCategory.is_active.is_(True))
            .order_by(LegalCategory.sort_order, LegalCategory.slug)
        )
        return list(result)

    @staticmethod
    async def get(session: AsyncSession, slug: str) -> LegalCategory | None:
        return await session.get(LegalCategory, slug)


class ConversationRepository:
    @staticmethod
    async def create(
        session: AsyncSession,
        user_id: UUID,
        category_slug: str | None,
        language: str,
        title: str = "New consultation",
    ) -> Conversation:
        conversation = Conversation(
            user_id=user_id,
            category_slug=category_slug,
            language=language,
            title=title[:160],
        )
        session.add(conversation)
        await session.flush()
        await session.refresh(conversation)
        return conversation

    @staticmethod
    async def get_owned(
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:
        return await session.scalar(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )

    @staticmethod
    async def list_owned(
        session: AsyncSession,
        user_id: UUID,
        limit: int,
        cursor: str | None,
    ) -> tuple[list[Conversation], str | None]:
        statement = select(Conversation).where(Conversation.user_id == user_id)
        if cursor:
            timestamp, item_id = decode_cursor(cursor)
            statement = statement.where(
                or_(
                    Conversation.updated_at < timestamp,
                    and_(
                        Conversation.updated_at == timestamp,
                        Conversation.id < item_id,
                    ),
                )
            )

        result = await session.scalars(
            statement.order_by(
                Conversation.updated_at.desc(), Conversation.id.desc()
            ).limit(limit + 1)
        )
        rows = list(result)
        has_more = len(rows) > limit
        items = rows[:limit]
        next_cursor = (
            encode_cursor(items[-1].updated_at, items[-1].id)
            if has_more and items
            else None
        )
        return items, next_cursor

    @staticmethod
    async def touch(conversation: Conversation) -> None:
        conversation.updated_at = datetime.now(UTC)


class MessageRepository:
    @staticmethod
    async def create(
        session: AsyncSession,
        conversation_id: UUID,
        role: str,
        content: str,
        sources: list[dict[str, object]] | None = None,
        message_type: str = "answer",
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sources=sources or [],
            message_type=message_type,
        )
        session.add(message)
        await session.flush()
        await session.refresh(message)
        return message

    @staticmethod
    async def list_after(
        session: AsyncSession,
        conversation_id: UUID,
        limit: int,
        cursor: str | None,
    ) -> tuple[list[Message], str | None]:
        statement = select(Message).where(Message.conversation_id == conversation_id)
        if cursor:
            timestamp, item_id = decode_cursor(cursor)
            statement = statement.where(
                or_(
                    Message.created_at > timestamp,
                    and_(
                        Message.created_at == timestamp,
                        Message.id > item_id,
                    ),
                )
            )

        result = await session.scalars(
            statement.order_by(Message.created_at, Message.id).limit(limit + 1)
        )
        rows = list(result)
        has_more = len(rows) > limit
        items = rows[:limit]
        next_cursor = (
            encode_cursor(items[-1].created_at, items[-1].id)
            if has_more and items
            else None
        )
        return items, next_cursor

    @staticmethod
    async def recent_for_chat(
        session: AsyncSession,
        conversation_id: UUID,
        limit: int = 12,
    ) -> list[Message]:
        result = await session.scalars(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc(), Message.id.desc())
            .limit(limit)
        )
        messages = list(reversed(result.all()))
        first_user_message = await session.scalar(
            select(Message)
            .where(
                Message.conversation_id == conversation_id,
                Message.role == "user",
            )
            .order_by(Message.created_at, Message.id)
            .limit(1)
        )
        if first_user_message and all(
            message.id != first_user_message.id for message in messages
        ):
            messages.insert(0, first_user_message)
        return messages

    @staticmethod
    async def count_clarifications(
        session: AsyncSession,
        conversation_id: UUID,
    ) -> int:
        result = await session.scalar(
            select(func.count(Message.id)).where(
                Message.conversation_id == conversation_id,
                Message.message_type == "clarification",
            )
        )
        return int(result or 0)

    @staticmethod
    async def get_assistant_owned(
        session: AsyncSession,
        message_id: UUID,
        user_id: UUID,
    ) -> Message | None:
        return await session.scalar(
            select(Message)
            .join(Conversation, Conversation.id == Message.conversation_id)
            .where(
                Message.id == message_id,
                Message.role == "assistant",
                Conversation.user_id == user_id,
            )
        )


class ProfileRepository:
    @staticmethod
    async def set_language(
        session: AsyncSession,
        user_id: UUID,
        language: str,
    ) -> None:
        statement = insert(Profile).values(
            id=user_id,
            preferred_language=language,
        )
        await session.execute(
            statement.on_conflict_do_update(
                index_elements=[Profile.id],
                set_={"preferred_language": language, "updated_at": func.now()},
            )
        )


class FeedbackRepository:
    @staticmethod
    async def create(
        session: AsyncSession,
        user_id: UUID,
        message_id: UUID,
        helpful: bool,
        comment: str | None,
    ) -> Feedback:
        feedback = Feedback(
            user_id=user_id,
            message_id=message_id,
            helpful=helpful,
            comment=comment,
        )
        session.add(feedback)
        await session.flush()
        await session.refresh(feedback)
        return feedback
