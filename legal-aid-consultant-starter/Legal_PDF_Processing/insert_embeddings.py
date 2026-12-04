
import argparse
import json
from pathlib import Path

import chromadb
import numpy as np


# Project paths
BASE_DIR = Path(__file__).resolve().parent
CHUNKS_DIR = BASE_DIR / "output" / "chunks_json"
DB_DIR = BASE_DIR / "chroma_db"

COLLECTION_NAME = "pakistan_legal_laws"


def load_chunks():
    """Load legal chunks from all JSON files."""

    chunks_by_id = {}

    for file in sorted(CHUNKS_DIR.glob("*.json")):

        with open(file, "r", encoding="utf-8") as f:
            chunks = json.load(f)

        for chunk in chunks:
            chunk_id = chunk["chunk_id"]

            if chunk_id in chunks_by_id:
                raise ValueError(
                    f"Duplicate chunk ID: {chunk_id}"
                )

            chunks_by_id[chunk_id] = chunk

    return chunks_by_id


def insert_embeddings(embedding_file):
    """Insert precomputed embeddings into ChromaDB."""

    # 1. Load embeddings
    data = np.load(embedding_file, allow_pickle=False)

    ids = data["ids"].tolist()
    embeddings = data["embeddings"]

    # 2. Validate embedding data
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate embedding IDs!")

    if len(ids) != len(embeddings):
        raise ValueError("Embedding count does not match IDs!")

    if embeddings.ndim != 2 or embeddings.shape[1] != 384:
        raise ValueError(
            "Expected 384-dimensional embeddings!"
        )

    # 3. Load original chunks
    chunks_by_id = load_chunks()

    missing_ids = set(ids) - set(chunks_by_id)

    if missing_ids:
        raise ValueError(
            f"{len(missing_ids)} embedding IDs have no matching chunks!"
        )

    print(f"Verified {len(ids)} matching chunks.")

    # 4. Prepare documents and metadata
    documents = [
        chunks_by_id[chunk_id]["text"]
        for chunk_id in ids
    ]

    metadatas = [
        {
            key: value
            for key, value in chunks_by_id[chunk_id]["metadata"].items()
            if value is not None
            and isinstance(value, (str, int, float, bool))
        }
        for chunk_id in ids
    ]

    # 5. Connect to ChromaDB
    client = chromadb.PersistentClient(
        path=str(DB_DIR)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    print("Chunks before insertion:", collection.count())

    # 6. Insert in batches
    batch_size = 100

    for i in range(0, len(ids), batch_size):

        end = i + batch_size

        collection.upsert(
            ids=ids[i:end],
            embeddings=embeddings[i:end].tolist(),
            documents=documents[i:end],
            metadatas=metadatas[i:end]
        )

        print(
            f"Processed {min(end, len(ids))}/{len(ids)} chunks"
        )

    print("Total chunks in ChromaDB:", collection.count())


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Insert legal embeddings into ChromaDB"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to an embeddings .npz file"
    )

    args = parser.parse_args()

    insert_embeddings(args.file)
