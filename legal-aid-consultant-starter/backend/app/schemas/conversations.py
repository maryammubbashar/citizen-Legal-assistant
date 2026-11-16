from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

LanguageCode = Literal["en", "ur", "ur-Latn", "pa"]


class ConversationCreate(BaseModel):
    category_slug: str | None = Field(default=None, max_length=80)
    language: LanguageCode = "en"


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_slug: str | None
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
    created_at: datetime


class MessagePage(BaseModel):
    items: list[MessageOut]
    next_cursor: str | None


class ChatRequest(BaseModel):
    conversation_id: UUID | None = None
    question: str = Field(min_length=1, max_length=2000)
    category_slug: str | None = Field(default=None, max_length=80)
    language: LanguageCode = "en"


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
