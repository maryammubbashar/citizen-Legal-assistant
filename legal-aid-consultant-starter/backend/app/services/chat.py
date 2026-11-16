import logging
from collections.abc import AsyncIterator
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.db.repositories import (
    CategoryRepository,
    ConversationRepository,
    MessageRepository,
    ProfileRepository,
)
from app.db.session import transaction_session
from app.models import Message
from app.schemas.conversations import ChatRequest
from app.services.errors import ServiceError
from app.services.llm.base import LLMMessage, LLMProvider, LLMProviderError

logger = logging.getLogger(__name__)
LEGAL_DISCLAIMER = "This is general information, not legal advice."
LANGUAGE_NAMES = {
    "en": "English",
    "ur": "Urdu",
    "ur-Latn": "Roman Urdu",
    "pa": "Punjabi",
}


@dataclass(frozen=True)
class ChatContext:
    user_id: UUID
    conversation_id: UUID
    category_title: str | None
    language: str
    question: str
    user_message: Message
    history: list[LLMMessage]


class ChatService:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        provider: LLMProvider,
    ) -> None:
        self._session_factory = session_factory
        self._provider = provider

    async def prepare(
        self,
        user_id: UUID,
        payload: ChatRequest,
    ) -> ChatContext:
        async with transaction_session(
            self._session_factory,
            "authenticated",
            user_id,
        ) as session:
            category = None
            if payload.category_slug:
                category = await CategoryRepository.get(session, payload.category_slug)
                if category is None or not category.is_active:
                    raise ServiceError(
                        422, "invalid_category", "Choose a valid legal category."
                    )

            if payload.conversation_id:
                conversation = await ConversationRepository.get_owned(
                    session,
                    payload.conversation_id,
                    user_id,
                )
                if conversation is None:
                    raise ServiceError(
                        404, "conversation_not_found", "Conversation not found."
                    )
                if category is None and conversation.category_slug:
                    category = await CategoryRepository.get(
                        session, conversation.category_slug
                    )
                history = await MessageRepository.recent_for_chat(
                    session, conversation.id
                )
                conversation.language = payload.language
                if payload.category_slug is not None:
                    conversation.category_slug = payload.category_slug
                if conversation.title == "New consultation":
                    conversation.title = payload.question[:160]
                await ConversationRepository.touch(conversation)
            else:
                conversation = await ConversationRepository.create(
                    session,
                    user_id,
                    payload.category_slug,
                    payload.language,
                    payload.question,
                )
                history = []

            await ProfileRepository.set_language(session, user_id, payload.language)
            user_message = await MessageRepository.create(
                session,
                conversation.id,
                "user",
                payload.question,
            )

        bounded_history = [
            LLMMessage(role=message.role, content=message.content[-4000:])
            for message in history
        ]
        return ChatContext(
            user_id=user_id,
            conversation_id=conversation.id,
            category_title=category.title if category else None,
            language=payload.language,
            question=payload.question,
            user_message=user_message,
            history=bounded_history,
        )

    async def stream(self, context: ChatContext) -> AsyncIterator[dict[str, object]]:
        yield {
            "event": "meta",
            "data": {
                "conversation_id": str(context.conversation_id),
                "message": self._message_payload(context.user_message),
            },
        }

        messages = [
            *context.history,
            LLMMessage(role="user", content=context.question),
        ]
        response_parts: list[str] = []
        try:
            async for chunk in self._provider.stream(
                messages,
                self._system_instruction(context),
            ):
                response_parts.append(chunk)
                yield {"event": "token", "data": {"text": chunk}}
        except LLMProviderError:
            logger.warning(
                "LLM provider request failed",
                extra={
                    "user_id": str(context.user_id),
                    "conversation_id": str(context.conversation_id),
                },
            )
            yield {
                "event": "error",
                "data": {
                    "code": "llm_unavailable",
                    "message": "The response could not be completed. Please try again.",
                },
            }
            return

        answer = "".join(response_parts).strip()
        if not answer:
            yield {
                "event": "error",
                "data": {
                    "code": "empty_response",
                    "message": "The assistant returned no response. Please try again.",
                },
            }
            return

        if LEGAL_DISCLAIMER.casefold() not in answer.casefold():
            answer = f"{answer}\n\n{LEGAL_DISCLAIMER}"
            yield {"event": "token", "data": {"text": f"\n\n{LEGAL_DISCLAIMER}"}}

        try:
            async with transaction_session(
                self._session_factory,
                "authenticated",
                context.user_id,
            ) as session:
                assistant_message = await MessageRepository.create(
                    session,
                    context.conversation_id,
                    "assistant",
                    answer,
                )
                conversation = await ConversationRepository.get_owned(
                    session,
                    context.conversation_id,
                    context.user_id,
                )
                if conversation is not None:
                    await ConversationRepository.touch(conversation)
        except SQLAlchemyError:
            logger.error(
                "Assistant message could not be saved",
                extra={
                    "user_id": str(context.user_id),
                    "conversation_id": str(context.conversation_id),
                },
            )
            yield {
                "event": "error",
                "data": {
                    "code": "message_save_failed",
                    "message": (
                        "The response was generated but could not be saved. "
                        "Please try again."
                    ),
                },
            }
            return

        yield {
            "event": "done",
            "data": {
                "conversation_id": str(context.conversation_id),
                "message": self._message_payload(assistant_message),
            },
        }

    @staticmethod
    def _message_payload(message: Message) -> dict[str, str]:
        return {
            "id": str(message.id),
            "role": message.role,
            "content": message.content,
            "created_at": message.created_at.isoformat(),
        }

    @staticmethod
    def _system_instruction(context: ChatContext) -> str:
        category = context.category_title or "general legal information"
        language = LANGUAGE_NAMES[context.language]
        return (
            "You are Rahnuma, a cautious legal-aid information assistant for "
            "Punjab and Federal law in Pakistan. You provide general information "
            "only; you are not a lawyer and do not give legal advice. Answer in "
            f"{language}. The selected topic is {category}. Ask a concise clarifying "
            "question when important facts are missing. This version has no "
            "verified legal document retrieval. Never invent statutes, case names, "
            "citations, legal sections, effective dates, or official contact "
            "details. If a legal fact cannot be stated reliably, say that it needs "
            "verification and suggest checking an official source or a qualified "
            "legal professional. Keep the answer clear and brief, and always "
            f"end with exactly: {LEGAL_DISCLAIMER}"
        )
