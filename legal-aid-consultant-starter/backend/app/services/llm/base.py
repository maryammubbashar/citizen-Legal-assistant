from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Protocol

from pydantic import BaseModel


@dataclass(frozen=True)
class LLMMessage:
    role: str
    content: str


class LLMProviderError(Exception):
    pass


class LLMProvider(Protocol):
    async def generate(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
    ) -> str: ...

    async def generate_structured(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
        response_schema: type[BaseModel],
    ) -> str: ...

    def stream(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
    ) -> AsyncIterator[str]: ...

    def close(self) -> None: ...
