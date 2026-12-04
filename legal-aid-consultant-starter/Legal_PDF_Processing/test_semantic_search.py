
import chromadb
import numpy as np

# Connect to existing ChromaDB
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("pakistan_legal_laws")

# Load the 3 query embeddings generated in Colab
data = np.load("embeddings/three_domain_queries.npz")
query_embeddings = data["embeddings"]
domains = data["domains"]

questions = [
    "What are the minimum wage rights of workers in Punjab?",
    "What is the procedure for divorce under Muslim family law?",
    "What are the rights of a tenant when a landlord wants to evict them?"
]

assert len(query_embeddings) == len(domains) == len(questions) == 3

print("Total chunks in ChromaDB:", collection.count())

# Search each legal domain
for i, domain in enumerate(domains):

    print("\n" + "=" * 55)
    print("DOMAIN:", domain)
    print("QUESTION:", questions[i])

    results = collection.query(
        query_embeddings=[query_embeddings[i].tolist()],
        n_results=3,
        where={"domain": str(domain)},
        include=["documents", "metadatas", "distances"]
    )

    # Display top 3 passages
    for j in range(len(results["ids"][0])):
        print(f"\nRESULT {j + 1}")
        print("Chunk ID:", results["ids"][0][j])
        print("Distance:", round(results["distances"][0][j], 4))
        print("Law:", results["metadatas"][0][j].get("title"))
        print("Source page:", results["metadatas"][0][j].get("source_page"))
        print("Legal text:")
        print(results["documents"][0][j][:700])
