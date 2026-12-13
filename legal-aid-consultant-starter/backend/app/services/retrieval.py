from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class RetrievedPassage:
    content: str
    source: str | None = None
    title: str | None = None
    page: str | int | None = None
    relevance: float | None = None


class Retriever(Protocol):
    async def retrieve(
        self,
        query: str,
        category_slug: str | None,
        language: str,
    ) -> list[RetrievedPassage]: ...


class NoOpRetriever:
    async def retrieve(
        self,
        query: str,
        category_slug: str | None,
        language: str,
    ) -> list[RetrievedPassage]:
        return []
