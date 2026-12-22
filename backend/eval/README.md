# Retrieval evaluation

Does the reranker earn its place? This compares three ways of picking passages, using 50 questions with known answers:

1. **keyword**: BM25, a baseline with no neural model
2. **vector**: BGE-small embeddings and FAISS, without reranking
3. **vector + reranker**: the top 10 from FAISS re-ordered by BGE-reranker-base, which is what the app does

It uses the app's own splitter, model names and top-10 candidate count.

```bash
cd backend
pip install -r requirements.txt
python -m eval.run_eval                 # retrieval scores; downloads about 1.3 GB of models the first time
python -m eval.run_eval --answers       # also generates answers with llama3.2:3b (needs Ollama running)
python -m eval.run_eval --keyword-only  # no model downloads
```

Latest results: [RESULTS.md](RESULTS.md). They come from one run on a MacBook Air; the scores were identical on a second run.

Results are written to `eval/RESULTS.md` and `eval/results.json`.

**How it is scored.** Each question has an evidence passage copied word for word from the documents. A retrieved chunk
is correct only if it contains that passage. Hit@k is the share of questions with a correct chunk in the top k.
MRR@10 rewards putting it higher. The 95% interval on the reranker's gain comes from resampling the questions.

**Limits.** 50 questions is a small set. The questions were written by looking at the evidence, then reworded to avoid
copying it. Another chunk may also answer a question without containing the exact passage, so scores are slightly low.
The `--answers` check only looks for key terms, so read the saved answers before quoting that number.

**Corpus.** 16 pages from the Kubernetes documentation (commit `2ae1bcc`), © The Kubernetes Authors, licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: site shortcodes, links and front matter were removed.
