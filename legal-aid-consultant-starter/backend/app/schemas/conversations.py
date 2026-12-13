from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.languages import LanguageCode


class ConversationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    language: LanguageCode = "en"


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_slug: str | None
    category_confidence: float
    category_source: Literal["ai", "user"]
    language: LanguageCode
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationPage(BaseModel):
    items: list[ConversationOut]
    next_cursor: str | None


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    role: Literal["user", "assistant"]
    content: str
    sources: list[dict[str, object]] = Field(default_factory=list)
    message_type: Literal["answer", "clarification"] = "answer"
    created_at: datetime


class MessagePage(BaseModel):
    items: list[MessageOut]
    next_cursor: str | None


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    conversation_id: UUID | None = None
    question: str = Field(min_length=1, max_length=2000)
    language: LanguageCode = "en"


class CategoryOverride(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_slug: str = Field(min_length=1, max_length=80)


class FeedbackCreate(BaseModel):
    message_id: UUID
    helpful: bool
    comment: str | None = Field(default=None, max_length=500)


class FeedbackOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    message_id: UUID
    helpful: bool
    comment: str | None
    created_at: datetime
