"""Run with: python -m pytest eval (no model downloads)."""
from eval.run_eval import Keyword, evaluate, gain_interval, has_term, load_data, relevant_chunks, report, summarise


def test_every_question_has_its_evidence_in_a_chunk():
    questions, chunks = load_data()
    assert len(questions) == 50
    missing = [q["id"] for q in questions if not relevant_chunks(q, chunks)]
    assert missing == []


def test_scores():
    assert summarise([1, 2, None, 5]) == {"hit@1": 0.25, "hit@3": 0.5, "hit@5": 0.75, "mrr@10": 0.425}


def test_rank_is_the_first_correct_chunk():
    class Fixed:
        def search(self, query):
            return [1, 0]
    r = evaluate(Fixed(), [{"question": "q", "evidence": "The  Answer"}], ["x the answer x", "other"])
    assert r["ranks"] == [2]


def test_keyword_search_prefers_matching_text():
    assert Keyword(["cats sleep", "dogs bark loudly", "fish swim"]).search("why do dogs bark")[0] == 1


def test_interval_and_verdict():
    assert gain_interval([2] * 50, [1] * 50) == (0.5, 0.5)
    assert gain_interval([1, 2] * 25, [2, 1] * 25)[0] < 0
    base = {"median_ms": 1}
    results = {"vector": {"ranks": [2, 1], **summarise([2, 1]), **base},
               "vector + reranker": {"ranks": [1, None], **summarise([1, None]), **base}}
    text = report(results, [{"question": "A"}, {"question": "B"}], 3)
    assert "- A (rank 2 to 1)" in text and "- B (rank 1 to none)" in text and "too close to call" in text


def test_key_terms_match_whole_words():
    assert has_term("It retries 6 times.", "6") and has_term("No, it cannot.", "no")
    assert not has_term("up to 60", "6") and not has_term("the node", "no") and not has_term("0.55", "55")
