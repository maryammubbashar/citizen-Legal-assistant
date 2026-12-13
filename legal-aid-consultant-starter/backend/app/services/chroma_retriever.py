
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
        domains = [domain] if domain else (
            list(CATEGORY_MAPPING.values()) if category_slug is None else []
        )
        if not domains:
            return []

        domain_results = []
        for search_domain in domains:
            domain_results.append(
                await asyncio.to_thread(
                    hybrid_search,
                    question=query,
                    domain=search_domain,
                    top_k=3,
                )
            )
        passages = []
        scored_results = sorted(
            (
                (float(result.get("score", 0.0)), result)
                for results in domain_results
                for result in results
            ),
            key=lambda item: item[0],
            reverse=True,
        )
        for score, result in scored_results:
            metadata = result.get("metadata") or {}
            title = metadata.get("title") or "Legal document"
            page = metadata.get("source_page")
            passages.append(
                RetrievedPassage(
                    content=result["text"],
                    source=(
                        f"{title}, page {page}" if page is not None else title
                    ),
                    title=title,
                    page=page,
                    relevance=score,
                )
            )
        return passages
