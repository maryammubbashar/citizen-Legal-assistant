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
    },
    "required": ["category", "confidence"],
}


@dataclass(frozen=True)
class CategoryClassificationResult:
    category_slug: str | None
    confidence: float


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
    ) -> CategoryClassificationResult:
        allowed_slugs = sorted(set(active_slugs))
        if not allowed_slugs:
            return CategoryClassificationResult(category_slug=None, confidence=0.0)

        raw_result = await self._provider.generate_structured(
            messages,
            self._system_instruction(allowed_slugs, current_category_slug),
            CATEGORY_CLASSIFICATION_SCHEMA,
        )
        try:
            output = CategoryClassificationOutput.model_validate(json.loads(raw_result))
        except (json.JSONDecodeError, TypeError, ValidationError) as exc:
            raise CategoryClassificationError(
                "The category classifier returned invalid structured data."
            ) from exc

        if (
            output.category == "unknown"
            or output.category not in allowed_slugs
            or output.confidence < self._confidence_threshold
        ):
            return CategoryClassificationResult(
                category_slug=None,
                confidence=output.confidence,
            )

        return CategoryClassificationResult(
            category_slug=output.category,
            confidence=output.confidence,
        )

    @staticmethod
    def _system_instruction(
        active_slugs: list[str],
        current_category_slug: str | None,
    ) -> str:
        return (
            "Classify the latest user message into exactly one active legal category. "
            "Use prior conversation messages and the current category to understand "
            "the latest message. Keep the current category unless the latest message "
            "clearly changes the legal topic. "
            "Return JSON matching the supplied schema, with category set to one of the "
            f"active slugs or the literal 'unknown'. Active slugs: "
            f"{json.dumps(active_slugs)}. Current category: "
            f"{current_category_slug or 'unknown'}. "
            "Do not return labels, explanations, or markdown."
        )
