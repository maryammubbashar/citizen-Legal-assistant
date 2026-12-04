
from pathlib import Path
from functools import lru_cache

import chromadb
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "chroma_db"

COLLECTION_NAME = "pakistan_legal_laws"
MODEL_NAME = "intfloat/multilingual-e5-small"

KEYWORDS = {
    "employment_labour": [
        "minimum wage", "minimum wages",
        "wages", "remuneration", "payment of wages"
    ],
    "family_law": [
        "divorce", "talaq", "dissolution of marriage",
        "notice", "arbitration council"
    ],
    "tenant_property": [
        "eviction", "evict", "rent tribunal",
        "landlord", "tenant"
    ]
}


def get_collection():
    client = chromadb.PersistentClient(path=str(DB_DIR))
    return client.get_collection(COLLECTION_NAME)



from functools import lru_cache

@lru_cache(maxsize=1)
def load_embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def generate_query_embedding(question):
    model = load_embedding_model()

    return model.encode(
        "query: " + question,
        normalize_embeddings=True
    )

    """
    Generate a query embedding locally.
    Requires sentence-transformers and PyTorch.
    """
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(MODEL_NAME)

    embedding = model.encode(
        "query: " + question,
        normalize_embeddings=True
    )

    return embedding


def hybrid_search(
    question,
    domain,
    top_k=3,
    query_embedding=None
):
    """
    Retrieve relevant legal passages.

    If query_embedding is provided, use it directly.
    Otherwise generate it using the E5 model.
    """

    if domain not in KEYWORDS:
        raise ValueError(f"Unsupported domain: {domain}")

    collection = get_collection()

    if query_embedding is None:
        query_embedding = generate_query_embedding(question)

    query_embedding = np.asarray(
        query_embedding, dtype=np.float32
    ).reshape(-1)

    if query_embedding.shape[0] != 384:
        raise ValueError("Expected 384-dimensional query embedding")

    # 1. Semantic search
    semantic = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=20,
        where={"domain": domain},
        include=["documents", "metadatas", "distances"]
    )

    # 2. Load chunks from the selected domain
    lexical = collection.get(
        where={"domain": domain},
        include=["documents", "metadatas"]
    )

    # 3. Keyword ranking
    keyword_items = []

    for chunk_id, text in zip(
        lexical["ids"], lexical["documents"]
    ):
        lower_text = text.lower()

        score = sum(
            1 for phrase in KEYWORDS[domain]
            if phrase in lower_text
        )

        if score > 0:
            keyword_items.append((chunk_id, score))

    keyword_items.sort(
        key=lambda item: (-item[1], item[0])
    )

    # 4. Reciprocal Rank Fusion
    scores = {}
    k = 60

    for rank, chunk_id in enumerate(
        semantic["ids"][0], start=1
    ):
        scores[chunk_id] = (
            scores.get(chunk_id, 0) + 1 / (k + rank)
        )

    for rank, (chunk_id, _) in enumerate(
        keyword_items, start=1
    ):
        scores[chunk_id] = (
            scores.get(chunk_id, 0) + 1 / (k + rank)
        )

    # 5. Reduce scores of introductory passages
    texts_by_id = dict(
        zip(lexical["ids"], lexical["documents"])
    )

    for chunk_id in scores:
        text = texts_by_id.get(chunk_id, "").lower()

        if "contents" in text[:150]:
            scores[chunk_id] *= 0.3

        elif (
            "be it enacted" in text
            and "short title" in text
        ):
            scores[chunk_id] *= 0.5

    # 6. Sort combined ranking
    ranked = sorted(
        scores,
        key=lambda chunk_id: (-scores[chunk_id], chunk_id)
    )[:top_k]

    if not ranked:
        return []

    # 7. Fetch original passages
    results = collection.get(
        ids=ranked,
        include=["documents", "metadatas"]
    )

    by_id = {
        chunk_id: (text, metadata)
        for chunk_id, text, metadata in zip(
            results["ids"],
            results["documents"],
            results["metadatas"]
        )
    }

    return [
        {
            "id": chunk_id,
            "score": scores[chunk_id],
            "text": by_id[chunk_id][0],
            "metadata": by_id[chunk_id][1]
        }
        for chunk_id in ranked
    ]


# Test using precomputed Colab embeddings
if __name__ == "__main__":

    data = np.load(
        BASE_DIR / "embeddings" / "three_domain_queries.npz"
    )

    questions = [
        "What are the minimum wage rights of workers in Punjab?",
        "What is the procedure for divorce under Muslim family law?",
        "What are the rights of a tenant when a landlord wants to evict them?"
    ]

    for i, domain in enumerate(data["domains"]):
        domain = str(domain)

        results = hybrid_search(
            question=questions[i],
            domain=domain,
            top_k=3,
            query_embedding=data["embeddings"][i]
        )

        print("\nDOMAIN:", domain)

        for rank, result in enumerate(results, start=1):
            print(
                rank,
                result["metadata"].get("title"),
                "| Page:",
                result["metadata"].get("source_page")
            )
