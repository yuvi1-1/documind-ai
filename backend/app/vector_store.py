from sentence_transformers import SentenceTransformer
import faiss
import pickle

from rag import load_pdf, split_text


# Load the embedding model
model = SentenceTransformer("BAAI/bge-small-en-v1.5")


# Load and split the PDF
text = load_pdf("documents/Concepts.pdf")
chunks = split_text(text)

print("Total chunks:", len(chunks))


# Convert chunks into embeddings
embeddings = model.encode(
    chunks,
    show_progress_bar=True
)

embeddings = embeddings.astype("float32")

faiss.normalize_L2(embeddings)


# Convert embeddings to FAISS-compatible format
dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)

index.add(embeddings)


# Save FAISS index
faiss.write_index(index, "vector.index")


# Save chunks separately
with open("chunks.pkl", "wb") as f:
    pickle.dump(chunks, f)


print("Vector database created successfully!")
print("Number of vectors:", index.ntotal)