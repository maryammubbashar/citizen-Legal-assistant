from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class LegalCategory(Base):
    __tablename__ = "legal_categories"
    __table_args__ = (
        CheckConstraint(
            "labels ? 'en' "
            "AND jsonb_typeof(labels) = 'object' "
            "AND jsonb_typeof(labels->'en') = 'string' "
            "AND char_length(labels->>'en') BETWEEN 1 AND 100",
            name="legal_categories_labels_check",
        ),
        CheckConstraint(
            "slug ~ '^[a-z0-9-]+$'",
            name="legal_categories_slug_check",
        ),
        CheckConstraint(
            "sort_order >= 0",
            name="legal_categories_sort_order_check",
        ),
        UniqueConstraint("sort_order", name="legal_categories_sort_order_key"),
        Index(
            "legal_categories_active_order_idx",
            "sort_order",
            "slug",
            postgresql_where=text("is_active"),
        ),
    )

    slug: Mapped[str] = mapped_column(Text, primary_key=True)
    labels: Mapped[dict[str, str]] = mapped_column(JSONB)
    sort_order: Mapped[int] = mapped_column(SmallInteger)
    is_active: Mapped[bool] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Profile(Base):
    __tablename__ = "profiles"

    id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), primary_key=True)
    preferred_language: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Conversation(Base):
    __tablename__ = "conversations"
    __table_args__ = (
        CheckConstraint(
            "category_confidence BETWEEN 0 AND 1",
            name="conversations_category_confidence_check",
        ),
        CheckConstraint(
            "category_source IN ('ai', 'user')",
            name="conversations_category_source_check",
        ),
        Index(
            "conversations_category_slug_idx",
            "category_slug",
            postgresql_where=text("category_slug IS NOT NULL"),
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    user_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True))
    category_slug: Mapped[str | None] = mapped_column(
        Text,
        ForeignKey("legal_categories.slug", ondelete="SET NULL"),
    )
    category_confidence: Mapped[Decimal] = mapped_column(
        Numeric(4, 3),
        server_default=text("0"),
    )
    category_source: Mapped[str] = mapped_column(
        Text,
        server_default=text("'ai'"),
    )
    language: Mapped[str] = mapped_column(Text)
    title: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (
        CheckConstraint(
            "message_type IN ('answer', 'clarification')",
            name="messages_type_check",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    conversation_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("conversations.id", ondelete="CASCADE"),
    )
    role: Mapped[str] = mapped_column(Text)
    content: Mapped[str] = mapped_column(Text)
    sources: Mapped[list[dict[str, object]]] = mapped_column(
        JSONB,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    message_type: Mapped[str] = mapped_column(
        Text,
        default="answer",
        server_default=text("'answer'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Feedback(Base):
    __tablename__ = "feedback"

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    user_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True))
    message_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("messages.id", ondelete="CASCADE"),
    )
    helpful: Mapped[bool] = mapped_column(Boolean)
    comment: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
