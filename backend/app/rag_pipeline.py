from sentence_transformers import SentenceTransformer
from FlagEmbedding import FlagReranker
import faiss
import pickle
import ollama

from app.rag import load_pdf, split_text


model = SentenceTransformer("BAAI/bge-small-en-v1.5")

reranker = FlagReranker(
    "BAAI/bge-reranker-base",
    use_fp16=False
)

index = faiss.read_index("vector.index")

with open("chunks.pkl", "rb") as f:
    chunks = pickle.load(f)


def retrieve_chunks(query, top_k=3):

    # Step 1: Retrieve candidate chunks using FAISS
    query_embedding = model.encode([query])
    query_embedding = query_embedding.astype("float32")
    faiss.normalize_L2(query_embedding)

    distances, indices = index.search(query_embedding, 10)

    candidates = []

    for i, index_position in enumerate(indices[0]):
        candidates.append({
            "text": chunks[index_position],
            "faiss_score": float(distances[0][i])
        })

    # Step 2: Rerank candidates using BGE reranker
    pairs = []

    for candidate in candidates:
        pairs.append([query, candidate["text"]])

    rerank_scores = reranker.compute_score(pairs)

    # Handle the case where there is only one candidate
    if isinstance(rerank_scores, float):
        rerank_scores = [rerank_scores]

    # Attach reranking scores
    for i, score in enumerate(rerank_scores):
        candidates[i]["rerank_score"] = float(score)

    # Step 3: Sort by reranker score
    candidates.sort(
        key=lambda x: x["rerank_score"],
        reverse=True
    )

    # Step 4: Return best chunks
    return candidates[:top_k]


def process_document(file_path):
    
    global index, chunks

    print("Processing document...")

    text = load_pdf(file_path)

    chunks = split_text(text)

    print("Number of chunks:", len(chunks))

    embeddings = model.encode(
        chunks,
        show_progress_bar=True
    )

    embeddings = embeddings.astype("float32")

    faiss.normalize_L2(embeddings)

    dimension = embeddings.shape[1]

    new_index = faiss.IndexFlatIP(dimension)

    new_index.add(embeddings)

    faiss.write_index(new_index, "vector.index")

    with open("chunks.pkl", "wb") as f:
        pickle.dump(chunks, f)
    
    index = new_index

    print("Document indexed successfully!")

    return len(chunks)


def generate_answer(query, chat_history=None):

    history_text = ""

    if chat_history:
        for message in chat_history:
            history_text += f"""
{message["role"].upper()}: {message["content"]}
"""

    results = retrieve_chunks(query, top_k=5)
    

    context = ""

    for i, result in enumerate(results):

        context += f"""
SOURCE {i + 1}:
{result["text"]}
"""

    prompt = f"""You are DocuMind AI, a technical documentation assistant.

Answer the user's question using the DOCUMENTATION provided below.

IMPORTANT:
- Use the documentation as the primary source of truth.
- If the documentation directly contains the answer, state it directly.
- Do not say that information is missing when the answer is explicitly present.
- Do not add unrelated information.
- Keep the answer concise.
- You may use information from any of the provided sources.

CONVERSATION HISTORY:
{history_text}

CURRENT QUESTION:
{query}

DOCUMENTATION:
{context}

Answer:
"""

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    answer = response["message"]["content"]

    sources = []

    for i, result in enumerate(results):
        sources.append({
            "source": i + 1,
            "text": result["text"],
            "score": float(result["rerank_score"])
        })

    return {
        "answer": answer,
        "sources": sources
    }