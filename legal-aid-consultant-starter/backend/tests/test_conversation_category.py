import asyncio
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.db.repositories import CategoryRepository, ConversationRepository
from app.schemas.conversations import ChatRequest
from app.services.chat import resolve_category_assignment
from app.services.classification import CategoryClassificationResult
from app.services.conversations import ConversationService
from app.services.errors import ServiceError


def test_ai_classification_does_not_replace_user_category():
    category_slug, confidence, source = resolve_category_assignment(
        CategoryClassificationResult(
            category_slug="tenant-property",
            confidence=0.94,
        ),
        current_category_slug="family",
        current_category_confidence=Decimal("1.000"),
        current_category_source="user",
        active_category_slugs={"family", "tenant-property"},
    )

    assert category_slug == "family"
    assert confidence == 1.0
    assert source == "user"


def test_chat_request_rejects_client_supplied_category():
    with pytest.raises(ValidationError):
        ChatRequest(question="My landlord changed the locks.", category_slug="family")


def test_user_override_sets_source_and_confidence(monkeypatch):
    conversation = SimpleNamespace(
        category_slug=None,
        category_confidence=Decimal("0.000"),
        category_source="ai",
        updated_at=None,
    )
    category = SimpleNamespace(is_active=True)
    session = SimpleNamespace(
        flush=AsyncMock(),
        refresh=AsyncMock(),
    )
    monkeypatch.setattr(
        ConversationRepository,
        "get_owned",
        AsyncMock(return_value=conversation),
    )
    monkeypatch.setattr(CategoryRepository, "get", AsyncMock(return_value=category))

    result = asyncio.run(
        ConversationService.override_category(
            session,
            uuid4(),
            uuid4(),
            "family",
        )
    )

    assert result.category_slug == "family"
    assert result.category_source == "user"
    assert result.category_confidence == Decimal("1.000")


def test_user_override_rejects_inactive_category(monkeypatch):
    conversation = SimpleNamespace(category_slug=None)
    category = SimpleNamespace(is_active=False)
    session = SimpleNamespace()
    monkeypatch.setattr(
        ConversationRepository,
        "get_owned",
        AsyncMock(return_value=conversation),
    )
    monkeypatch.setattr(CategoryRepository, "get", AsyncMock(return_value=category))

    with pytest.raises(ServiceError) as error:
        asyncio.run(
            ConversationService.override_category(
                session,
                uuid4(),
                uuid4(),
                "family",
            )
        )

    assert error.value.code == "invalid_category"
