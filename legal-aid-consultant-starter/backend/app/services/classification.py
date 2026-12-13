import json
import math
import re
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from app.services.llm.base import LLMMessage, LLMProvider


class CategoryClassificationError(Exception):
    pass


class CategoryClassificationOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: str = Field(min_length=1, max_length=80)
    confidence: float = Field(ge=0, le=1)
    needs_clarification: bool = False
    clarifying_question: str = ""

    @field_validator("category")
    @classmethod
    def validate_category_slug(cls, value: str) -> str:
        if value != "unknown" and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
            raise ValueError("Category must be a slug or 'unknown'.")
        return value

    @field_validator("confidence", mode="before")
    @classmethod
    def validate_confidence_number(cls, value: object) -> object:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Confidence must be a JSON number.")
        if not math.isfinite(float(value)):
            raise ValueError("Confidence must be finite.")
        return value


CATEGORY_CLASSIFICATION_SCHEMA: dict[str, object] = {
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


@dataclass(frozen=True)
class CategoryClassificationResult:
    category_slug: str | None
    confidence: float
    needs_clarification: bool = False
    clarifying_question: str = ""


class CategoryClassificationService:
    def __init__(
        self,
        provider: LLMProvider,
        confidence_threshold: float,
    ) -> None:
        if not 0 <= confidence_threshold <= 1:
            raise ValueError("Category confidence threshold must be between 0 and 1.")
        self._provider = provider
        self._confidence_threshold = confidence_threshold

    async def classify(
        self,
        messages: list[LLMMessage],
        active_slugs: list[str],
        current_category_slug: str | None = None,
        language: str = "en",
    ) -> CategoryClassificationResult:
        allowed_slugs = sorted(set(active_slugs))
        if not allowed_slugs:
            return CategoryClassificationResult(category_slug=None, confidence=0.0)

        raw_result = await self._provider.generate_structured(
            messages,
            self._system_instruction(
                allowed_slugs,
                current_category_slug,
                language,
            ),
            CATEGORY_CLASSIFICATION_SCHEMA,
        )
        try:
            data = json.loads(raw_result)
        except (json.JSONDecodeError, TypeError):
            return CategoryClassificationResult(category_slug=None, confidence=0.0)

        try:
            output = CategoryClassificationOutput.model_validate(data)
        except ValidationError as exc:
            raise CategoryClassificationError(
                "The category classifier returned invalid structured data."
            ) from exc

        needs_clarification = (
            output.needs_clarification and bool(output.clarifying_question.strip())
        )
        clarifying_question = output.clarifying_question.strip()
        if (
            output.category == "unknown"
            or output.category not in allowed_slugs
            or output.confidence < self._confidence_threshold
        ):
            return CategoryClassificationResult(
                category_slug=None,
                confidence=output.confidence,
                needs_clarification=needs_clarification,
                clarifying_question=clarifying_question,
            )

        return CategoryClassificationResult(
            category_slug=output.category,
            confidence=output.confidence,
            needs_clarification=needs_clarification,
            clarifying_question=clarifying_question,
        )

    @staticmethod
    def _system_instruction(
        active_slugs: list[str],
        current_category_slug: str | None,
        language: str,
    ) -> str:
        language_names = {
            "en": "English",
            "ur": "Urdu",
            "ur-Latn": "Roman Urdu",
            "pa": "Punjabi",
        }
        return (
            "Classify the latest user message into exactly one active legal category. "
            "Use prior conversation messages and the current category to understand "
            "the latest message. Keep the current category unless the latest message "
            "clearly changes the legal topic. "
            "Set needs_clarification to true only when key facts are missing and "
            "a useful general answer is not possible, such as a message like "
            "'my landlord is bad' or 'I need help'. Set it to false if useful "
            "general information can be given; do not ask for details just to "
            "make an answer more specific. When true, ask exactly one short, "
            f"useful question in {language_names[language]}. When false, use an "
            "empty clarifying_question. "
            "Return JSON matching the supplied schema, with category set to one "
            "of the active slugs or the literal 'unknown'. Active slugs: "
            f"{json.dumps(active_slugs)}. Current category: "
            f"{current_category_slug or 'unknown'}. "
            "Do not return labels, explanations, or markdown."
        )
