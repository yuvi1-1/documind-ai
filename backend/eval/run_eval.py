"""Compare keyword search, vector search, and vector search + reranker on 50 questions. See README.md."""
import argparse
import json
import math
import random
import re
import time
from collections import Counter
from pathlib import Path

from app.rag import split_text

HERE = Path(__file__).parent
CANDIDATES = 10  # the app fetches 10 chunks from FAISS, then reranks them
KS = (1, 3, 5)


def normalise(text):
    return re.sub(r"\s+", " ", text).lower()


def load_data():
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    chunks = []
    for path in sorted((HERE / "corpus").glob("*.md")):
        chunks += split_text(path.read_text(encoding="utf-8"))
    return questions, chunks


def relevant_chunks(question, chunks):
    evidence = normalise(question["evidence"])
    return {i for i, c in enumerate(chunks) if evidence in normalise(c)}


class Keyword:
    """BM25 with the usual k1=1.5, b=0.75."""

    def __init__(self, chunks):
        self.docs = [Counter(self.words(c)) for c in chunks]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.average = sum(self.lengths) / len(self.lengths)
        seen = Counter(w for d in self.docs for w in d)
        self.idf = {w: math.log(1 + (len(chunks) - n + 0.5) / (n + 0.5)) for w, n in seen.items()}

    @staticmethod
    def words(text):
        return re.findall(r"[a-z0-9]+", text.lower())

    def search(self, query, k=CANDIDATES):
        def score(i):
            doc, norm = self.docs[i], 1.5 * (0.25 + 0.75 * self.lengths[i] / self.average)
            return sum(self.idf[w] * doc[w] * 2.5 / (doc[w] + norm) for w in self.words(query) if w in doc)
        return sorted(range(len(self.docs)), key=score, reverse=True)[:k]


class Vector:
    def __init__(self, chunks):
        import faiss
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer("BAAI/bge-small-en-v1.5")
        vectors = self.model.encode(chunks, show_progress_bar=True, normalize_embeddings=True).astype("float32")
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def search(self, query, k=CANDIDATES):
        vector = self.model.encode([query], normalize_embeddings=True).astype("float32")
        return [int(i) for i in self.index.search(vector, k)[1][0]]


class Reranked:
    def __init__(self, chunks, vector):
        from FlagEmbedding import FlagReranker
        self.chunks, self.vector = chunks, vector
        self.model = FlagReranker("BAAI/bge-reranker-base", use_fp16=False)

    def search(self, query, k=CANDIDATES):
        found = self.vector.search(query, CANDIDATES)
        scores = self.model.compute_score([[query, self.chunks[i]] for i in found])
        ranked = sorted(zip(scores, found), key=lambda pair: pair[0], reverse=True)
        return [i for _, i in ranked][:k]


def evaluate(searcher, questions, chunks):
    ranks, times = [], []
    for q in questions:
        start = time.perf_counter()
        found = searcher.search(q["question"])
        times.append(time.perf_counter() - start)
        good = relevant_chunks(q, chunks)
        ranks.append(next((r for r, i in enumerate(found, 1) if i in good), None))
    return {"ranks": ranks, "median_ms": round(sorted(times)[len(times) // 2] * 1000, 1), **summarise(ranks)}


def summarise(ranks):
    n = len(ranks)
    out = {f"hit@{k}": round(sum(r is not None and r <= k for r in ranks) / n, 3) for k in KS}
    out["mrr@10"] = round(sum(1 / r for r in ranks if r) / n, 3)
    return out


def gain_interval(before, after, rounds=5000):
    """95% bootstrap interval for the change in MRR, resampling questions."""
    gains = [(1 / b if b else 0) - (1 / a if a else 0) for a, b in zip(before, after)]
    rng = random.Random(0)
    means = sorted(sum(rng.choices(gains, k=len(gains))) / len(gains) for _ in range(rounds))
    return round(means[int(rounds * 0.025)], 3), round(means[int(rounds * 0.975)], 3)


def has_term(text, term):
    """Whole-word match, so "1" does not match "10" or "0.1", and "no" does not match "node"."""
    return re.search(rf"(?<![\w.]){re.escape(term)}(?!\w|\.\d)", text, re.I) is not None


def generate_answers(searcher, questions, chunks):
    import ollama
    out = []
    for q in questions:
        context = "\n\n".join(f"SOURCE {n}:\n{chunks[i]}" for n, i in enumerate(searcher.search(q["question"], 5), 1))
        prompt = ("Answer the question using only the documentation. Be concise.\n\n"
                  f"QUESTION:\n{q['question']}\n\nDOCUMENTATION:\n{context}\n\nAnswer:")
        reply = ollama.chat(model="llama3.2:3b", messages=[{"role": "user", "content": prompt}],
                            options={"temperature": 0, "seed": 0})["message"]["content"]
        ok = any(has_term(reply, t) for t in q["answer_any"])
        out.append({"id": q["id"], "question": q["question"], "answer": reply,
                    "has_key_term": ok if q["answer_any"] else None})
    return out


def report(results, questions, n_chunks):
    lines = ["# Retrieval results", "", f"{len(questions)} questions, {n_chunks} chunks.", "",
             "| Method | Hit@1 | Hit@3 | Hit@5 | MRR@10 | Median time per query |", "|---|---|---|---|---|---|"]
    for name, r in results.items():
        lines.append(f"| {name} | {r['hit@1']:.0%} | {r['hit@3']:.0%} | {r['hit@5']:.0%} | {r['mrr@10']:.3f} | {r['median_ms']} ms |")
    if "vector + reranker" in results:
        before, after = results["vector"]["ranks"], results["vector + reranker"]["ranks"]
        low, high = gain_interval(before, after)
        verdict = "a reliable gain" if low > 0 else "a reliable loss" if high < 0 else "too close to call with this many questions"
        lines += ["", f"Reranker's change in MRR@10: {results['vector + reranker']['mrr@10'] - results['vector']['mrr@10']:+.3f} "
                      f"(95% interval {low:+.3f} to {high:+.3f}): {verdict}.", ""]
        for title, test in (("Questions the reranker improved", lambda a, b: (b or 99) < (a or 99)),
                            ("Questions the reranker made worse", lambda a, b: (b or 99) > (a or 99))):
            lines.append(f"**{title}**\n")
            rows = [f"- {q['question']} (rank {a or 'none'} to {b or 'none'})" for q, a, b in zip(questions, before, after) if test(a, b)]
            lines += (rows or ["- none"]) + [""]
    return "\n".join(lines).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keyword-only", action="store_true")
    ap.add_argument("--answers", action="store_true", help="also answer with llama3.2:3b, with and without the reranker")
    args = ap.parse_args()

    questions, chunks = load_data()
    searchers = {"keyword": Keyword(chunks)}
    if not args.keyword_only:
        searchers["vector"] = Vector(chunks)
        searchers["vector + reranker"] = Reranked(chunks, searchers["vector"])
    results = {name: evaluate(s, questions, chunks) for name, s in searchers.items()}
    text = report(results, questions, len(chunks))

    if args.answers and not args.keyword_only:
        for name in ("vector", "vector + reranker"):
            answers = generate_answers(searchers[name], questions, chunks)
            results[name]["answers"] = answers
            graded = [a["has_key_term"] for a in answers if a["has_key_term"] is not None]
            text += f"\nAnswers containing the key term, {name}: {sum(graded)}/{len(graded)}\n"

    print(text)
    if not args.keyword_only:
        (HERE / "RESULTS.md").write_text(text, encoding="utf-8")
        (HERE / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
