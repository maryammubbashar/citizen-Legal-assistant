
import asyncio
import sys
from pathlib import Path

from app.services.retrieval import RetrievedPassage

PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from Legal_PDF_Processing.hybrid_search import hybrid_search


CATEGORY_MAPPING = {
    "tenant-property": "tenant_property",
    "family": "family_law",
    "employer-labour": "employment_labour",
}


class ChromaHybridRetriever:
    async def retrieve(
        self,
        query: str,
        category_slug: str | None,
        language: str,
    ) -> list[RetrievedPassage]:

        domain = CATEGORY_MAPPING.get(category_slug)

        if domain is None:
            return []

        results = await asyncio.to_thread(
            hybrid_search,
            question=query,
            domain=domain,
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
