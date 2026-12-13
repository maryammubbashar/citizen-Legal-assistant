import asyncio

import pytest

from app.services.classification import (
    CATEGORY_CLASSIFICATION_SCHEMA,
    CategoryClassificationError,
    CategoryClassificationService,
)
from app.services.llm.base import LLMMessage


class StubProvider:
    def __init__(self, response: str) -> None:
        self.response = response
        self.messages: list[LLMMessage] = []
        self.system_instruction = ""
        self.response_schema = None

    async def generate_structured(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
        response_schema: dict[str, object],
    ) -> str:
        self.messages = messages
        self.system_instruction = system_instruction
        self.response_schema = response_schema
        return self.response


def classify(response: str, threshold: float = 0.6):
    provider = StubProvider(response)
    service = CategoryClassificationService(provider, threshold)
    result = asyncio.run(
        service.classify(
            [LLMMessage(role="user", content="My landlord changed the locks.")],
            ["tenant-property", "family"],
        )
    )
    return result, provider


def test_classifies_valid_active_slug_and_sends_structured_schema():
    result, provider = classify('{"category":"tenant-property","confidence":0.93}')

    assert result.category_slug == "tenant-property"
    assert result.confidence == 0.93
    assert provider.response_schema == CATEGORY_CLASSIFICATION_SCHEMA
    assert provider.response_schema == {
        "type": "OBJECT",
        "properties": {
            "category": {"type": "STRING"},
            "confidence": {"type": "NUMBER"},
            "needs_clarification": {"type": "BOOLEAN"},
            "clarifying_question": {"type": "STRING"},
        },
        "required": [
            "category",
            "confidence",
            "needs_clarification",
            "clarifying_question",
        ],
    }
    assert not _contains_schema_key(provider.response_schema, "additionalProperties")
    assert not _contains_schema_key(provider.response_schema, "additional_properties")
    assert "tenant-property" in provider.system_instruction
    assert provider.messages[0].content == "My landlord changed the locks."


def _contains_schema_key(value: object, key: str) -> bool:
    if isinstance(value, dict):
        return key in value or any(
            _contains_schema_key(nested, key) for nested in value.values()
        )
    if isinstance(value, list):
        return any(_contains_schema_key(nested, key) for nested in value)
    return False


@pytest.mark.parametrize(
    "response",
    [
        '{"category":"unknown","confidence":0.91}',
        '{"category":"inactive-category","confidence":0.91}',
    ],
)
def test_rejects_unknown_or_inactive_category(response):
    result, _ = classify(response)

    assert result.category_slug is None


def test_treats_low_confidence_as_unknown():
    result, _ = classify('{"category":"tenant-property","confidence":0.59}')

    assert result.category_slug is None
    assert result.confidence == 0.59


def test_malformed_json_defaults_to_answering():
    result, _ = classify('{"category":"tenant-property",')

    assert result.category_slug is None
    assert result.needs_clarification is False
    assert result.clarifying_question == ""


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        (
            '"needs_clarification":true,"clarifying_question":"What happened?"',
            True,
        ),
        (
            '"needs_clarification":false,"clarifying_question":""',
            False,
        ),
    ],
)
def test_classifies_clarification_flag(fields, expected):
    result, _ = classify(
        '{"category":"tenant-property","confidence":0.9,' + fields + '}'
    )

    assert result.needs_clarification is expected
    assert result.clarifying_question == (
        "What happened?" if expected else ""
    )


def test_unclear_then_clear_sequence_uses_prior_clarification_messages():
    provider = StubProvider(
        '{"category":"unknown","confidence":0.9,'
        '"needs_clarification":true,'
        '"clarifying_question":"What did your landlord do?"}'
    )
    service = CategoryClassificationService(provider, 0.6)
    history = [
        LLMMessage(role="user", content="My landlord is bad."),
    ]

    first = asyncio.run(service.classify(history, ["tenant-property"], language="en"))

    assert first.needs_clarification is True
    provider.response = (
        '{"category":"tenant-property","confidence":0.9,'
        '"needs_clarification":false,"clarifying_question":""}'
    )
    follow_up = [
        *history,
        LLMMessage(
            role="assistant",
            content="What did your landlord do?",
        ),
        LLMMessage(
            role="user",
            content="He changed the locks while my things were inside.",
        ),
    ]

    second = asyncio.run(
        service.classify(follow_up, ["tenant-property"], language="en")
    )

    assert second.needs_clarification is False
    assert second.category_slug == "tenant-property"
    assert provider.messages == follow_up


@pytest.mark.parametrize(
    "response",
    [
        '{"category":"tenant-property","confidence":1.1}',
        '{"category":"tenant-property","confidence":true}',
        '{"category":"tenant-property","confidence":0.9,"extra":"value"}',
    ],
)
def test_rejects_invalid_structured_output(response):
    with pytest.raises(CategoryClassificationError):
        classify(response)
