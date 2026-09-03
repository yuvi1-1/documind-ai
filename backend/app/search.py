from sentence_transformers import SentenceTransformer
import faiss
import pickle


model = SentenceTransformer("BAAI/bge-small-en-v1.5")

index = faiss.read_index("vector.index")

with open("chunks.pkl", "rb") as f:
    chunks = pickle.load(f)


query = "What is the smallest deployable unit in Kubernetes?"

query_embedding = model.encode([query])

query_embedding = query_embedding.astype("float32")
faiss.normalize_L2(query_embedding)

distances, indices = index.search(
    query_embedding,
    k=5
)


print("\nTop 5 relevant chunks:\n")

for i, index_position in enumerate(indices[0]):
    print(f"\n--- Result {i + 1} ---")
    print("Distance:", distances[0][i])
    print(chunks[index_position])