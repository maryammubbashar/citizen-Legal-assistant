
import asyncio

from app.services.retrieval import RetrievedPassage
from hybrid_search import hybrid_search


class ChromaHybridRetriever:
    async def retrieve(
        self,
        query: str,
        category_slug: str | None,
        language: str,
    ) -> list[RetrievedPassage]:

        if category_slug not in {
            "employment_labour",
            "family_law",
            "tenant_property",
        }:
            return []

        results = await asyncio.to_thread(
            hybrid_search,
            question=query,
            domain=category_slug,
            top_k=3,
        )

        passages = []

        for result in results:
            metadata = result["metadata"] or {}

            title = metadata.get("title", "Legal document")
            page = metadata.get("source_page", "Unknown")

            passages.append(
                RetrievedPassage(
                    content=result["text"],
                    source=f"{title}, page {page}",
                )
            )

        return passages
