
import chromadb

# Connect to the local database
client = chromadb.PersistentClient(path="./chroma_db")

# Create a collection for our legal documents
collection = client.get_or_create_collection(
    name="pakistan_legal_laws"
)

print("ChromaDB initialized successfully!")
print("Collection:", collection.name)
print("Documents stored:", collection.count())
