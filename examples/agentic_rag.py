"""Agentic RAG: search as a tool, with citations you can check (chapter 20).

Runs offline. The "model" is rule-based so the steps are visible and repeatable:
it splits a multi-part question, searches per part, reranks, answers with a
quote per claim, then checks every quote against the document it cites.

    python agentic_rag.py
"""

import re

DOCS = {
    "refunds": "Refunds are available within 30 days of purchase for monthly plans. "
               "Annual plans can be refunded within 45 days of the purchase date. "
               "Refunds go back to the original payment method within 7 working days.",
    "addons": "Add-on courses are not refundable once the course has started. "
              "If the add-on has not been started, its fee is refunded together with the plan refund.",
    "plans": "The annual plan costs 12000 rupees and includes the core course library. "
             "Add-on courses are bought separately.",
    "support": "Support answers within 24 hours on working days. Escalations go to the programme office.",
}

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "do", "does", "did",
    "i", "you", "it", "we", "they", "can", "could", "still", "get", "of", "to", "in",
    "on", "for", "with", "and", "or", "if", "my", "me", "this", "that", "what", "how",
}


def stem(word):
    """Crude normalisation: keep the first five letters, so refund, refunded and
    refundable match. A real system uses a proper stemmer or an embedding model."""
    return word[:5]


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in words if w not in STOPWORDS]


def search(query, docs=None, k=3):
    """First pass: cheap keyword overlap, the way a retrieval call returns candidates."""
    docs = DOCS if docs is None else docs
    wanted = set(tokenize(query))
    hits = []
    for doc_id, text in docs.items():
        overlap = wanted & set(tokenize(text))
        if overlap:
            hits.append({"id": doc_id, "hits": len(overlap), "text": text})
    hits.sort(key=lambda h: -h["hits"])
    return hits[:k]


def rerank(candidates, subquestion):
    """Second pass: score coverage of this sub-question, not raw overlap."""
    wanted = set(tokenize(subquestion))
    out = []
    for c in candidates:
        covered = wanted & set(tokenize(c["text"]))
        out.append(dict(c, score=round(len(covered) / (len(wanted) or 1), 3)))
    out.sort(key=lambda c: -c["score"])
    return out


def decompose(question):
    """Split a multi-part question. A model does this in a real system."""
    parts = re.split(r",\s*and\s+|\?\s*and\s+|\band\s+", question)
    return [p.strip(" ?.,") for p in parts if p.strip(" ?.,")]


def best_sentence(text, subquestion):
    """Pick the sentence that covers most of the sub-question."""
    wanted = set(tokenize(subquestion))
    sentences = [s.strip() for s in re.split(r"(?<=\.)\s+", text) if s.strip()]
    best, best_score = sentences[0], -1
    for s in sentences:
        score = len(wanted & set(tokenize(s)))
        if score > best_score:
            best, best_score = s, score
    return best


def normalize(text):
    return re.sub(r"\s+", " ", text.strip().lower())


def verify_citations(claims, docs=None):
    """Every claim must quote the document it cites. This is code, not a prompt."""
    docs = DOCS if docs is None else docs
    problems = []
    for c in claims:
        source = normalize(docs.get(c["source"], ""))
        if normalize(c["claim"]) not in source:
            problems.append({"claim": c["claim"], "source": c["source"],
                             "why": "the quote does not appear in the cited document"})
    return problems


def answer(question, docs=None, max_rounds=2, min_support=0.3):
    """Retrieve per sub-question, stop when each has support, then verify the quotes."""
    docs = DOCS if docs is None else docs
    subquestions = decompose(question)
    resolved, trace = {}, []
    for round_no in range(1, max_rounds + 1):
        for sq in subquestions:
            if sq in resolved:
                continue
            ranked = rerank(search(sq, docs), sq)
            trace.append({"round": round_no, "subquestion": sq,
                          "candidates": [(c["id"], c["score"]) for c in ranked]})
            if ranked and ranked[0]["score"] >= min_support:
                resolved[sq] = {"claim": best_sentence(ranked[0]["text"], sq),
                                "source": ranked[0]["id"]}
    claims = [resolved[sq] for sq in subquestions if sq in resolved]
    missing = [sq for sq in subquestions if sq not in resolved]
    problems = verify_citations(claims, docs)
    return {
        "status": "ok" if not missing and not problems else "partial",
        "claims": claims,
        "missing": missing,
        "problems": problems,
        "trace": trace,
    }


def show(question, **kwargs):
    result = answer(question, **kwargs)
    print("Q:", question)
    for step in result["trace"]:
        print("  round %d | %s" % (step["round"], step["subquestion"]))
        print("    candidates:", ", ".join("%s %.2f" % (i, s) for i, s in step["candidates"]) or "none")
    for c in result["claims"]:
        print('  answer: "%s" [%s]' % (c["claim"], c["source"]))
    for sq in result["missing"]:
        print('  no support found for: "%s" -> say you do not know' % sq)
    for p in result["problems"]:
        print("  citation problem:", p["why"], "|", p["claim"])
    print("  status:", result["status"])
    print()
    return result


def demo():
    show("I bought the annual plan in March. Can I still get a refund after 40 days, "
         "and does it cover the add-on course?")
    show("Do you sell gift cards in bulk?")
    print("A fabricated quote, caught by code rather than trusted:")
    print(" ", verify_citations([{"claim": "Annual plans can be refunded within 60 days.",
                                  "source": "refunds"}]))


if __name__ == "__main__":
    demo()
