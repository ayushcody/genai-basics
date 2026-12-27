"""Evaluating RAG: retrieval metrics first, then whether the answer is grounded.

Runs offline, no dependencies:

    python rag_eval.py

An answer eval that only reads the final text hides a broken retriever: the
model answers from its own knowledge and the score looks fine. Score the two
halves separately, and gate on retrieval before you look at the answer.
"""

import math
import re
from collections import Counter

STOPWORDS = set("""
a an the of to in on for is are was were be been by with and or not from at as
it its this that can could i my we you your how what when where do does did
""".split())

CORPUS = {
    "d1": "Weekend hours are 9 am to 5 pm. Weekday hours are 8 am to 9 pm. "
          "The reading room closes thirty minutes before the building.",
    "d2": "Members may borrow up to 5 books at a time for 21 days. "
          "Renewals are allowed twice unless another member has reserved the item.",
    "d3": "Late returns are charged 2 rupees per book per day. "
          "The maximum late fee per book is 100 rupees.",
    "d4": "Membership costs 500 rupees a year for students and 1200 rupees a year "
          "for others. A replacement card costs 150 rupees.",
    "d5": "Study rooms can be booked for two hours at a time, up to 7 days in "
          "advance, from the booking desk on the first floor.",
    "d6": "The library does not accept donations of textbooks older than ten "
          "years, magazines, or damaged items.",
}

# A hand-written map for the two failures the golden set catches. Not a general
# solution: it is there to show that expansion moves recall and to show how
# little of a retriever's behaviour a keyword index actually covers.
SYNONYMS = {
    "saturday": ["weekend"],
    "sunday": ["weekend"],
    "open": ["hours"],
    "opening": ["hours"],
    "price": ["costs"],
    "fine": ["fee"],
}

SUFFIXES = ("ations", "ation", "ings", "ing", "ies", "es", "ed", "als", "al", "s")


def root(word):
    """Crude suffix stripping. A real stemmer does more; this is enough to show why."""
    for suffix in SUFFIXES:
        if len(word) - len(suffix) >= 4 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def tokenize(text, expand=False):
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]
    if not expand:
        return words
    out = []
    for word in words:
        out.append(root(word))
        out.extend(SYNONYMS.get(word, []))
    return out


class Index:
    """BM25 over a dict of doc_id -> text. k1 and b are the usual defaults."""

    def __init__(self, corpus, expand=False):
        self.expand = expand
        self.docs = {doc_id: tokenize(text, expand) for doc_id, text in corpus.items()}
        self.df = Counter()
        for tokens in self.docs.values():
            self.df.update(set(tokens))
        self.n = len(self.docs)
        self.avg_len = sum(len(t) for t in self.docs.values()) / max(1, self.n)

    def scores(self, query, k1=1.5, b=0.75):
        terms = tokenize(query, self.expand)
        out = {}
        for doc_id, tokens in self.docs.items():
            tf = Counter(tokens)
            total = 0.0
            for term in terms:
                if term not in tf:
                    continue
                idf = math.log(1 + (self.n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                freq = tf[term]
                dl = len(tokens)
                total += idf * (freq * (k1 + 1)) / (freq + k1 * (1 - b + b * dl / self.avg_len))
            out[doc_id] = total
        return out

    def rank(self, query, k=3):
        scores = self.scores(query)
        ordered = [d for d, s in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0])) if s > 0]
        return ordered[:k]


# ---------- retrieval metrics ----------

def recall_at_k(ranked, gains, k):
    """Share of the supporting chunks that made it into the top k."""
    support = {d for d, g in gains.items() if g > 0}
    if not support:
        return None  # an unanswerable question has nothing to recall
    return len(support & set(ranked[:k])) / len(support)


def precision_at_k(ranked, gains, k):
    top = ranked[:k]
    if not top:
        return 0.0
    return sum(1 for d in top if gains.get(d, 0) > 0) / len(top)


def reciprocal_rank(ranked, gains):
    for position, doc_id in enumerate(ranked, start=1):
        if gains.get(doc_id, 0) > 0:
            return 1.0 / position
    return 0.0


def ndcg_at_k(ranked, gains, k):
    """Graded gain, discounted by log2 of the rank. 1.0 means the ideal order."""
    dcg = sum(gains.get(d, 0) / math.log2(i + 2) for i, d in enumerate(ranked[:k]))
    ideal = sorted(gains.values(), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


# ---------- answer checks that need no model ----------

def normalize(text):
    return re.sub(r"\s+", " ", text.lower()).strip()


def check_answer(answer, corpus):
    """A claim is grounded only if its quote is really in the document it cites."""
    if answer is None:
        return {"claims": 0, "cited": 0, "valid": 0, "grounded": True, "abstained": True}
    claims = answer["claims"]
    cited = [c for c in claims if c.get("doc") and c.get("quote")]
    valid = [c for c in cited if normalize(c["quote"]) in normalize(corpus.get(c["doc"], ""))]
    return {
        "claims": len(claims),
        "cited": len(cited),
        "valid": len(valid),
        "grounded": bool(claims) and len(valid) == len(claims),
        "abstained": False,
    }


GOLDEN = [
    {"q": "How many books can I borrow at a time?", "gains": {"d2": 2},
     "answer": {"claims": [{"text": "5 books for 21 days", "doc": "d2",
                            "quote": "borrow up to 5 books at a time for 21 days"}]}},
    {"q": "What is the late fee for a book?", "gains": {"d3": 2},
     "answer": {"claims": [
         {"text": "2 rupees per book per day", "doc": "d3", "quote": "Late returns are charged 2 rupees per book per day"},
         {"text": "the first day is free", "doc": None, "quote": None}]}},
    {"q": "What does membership cost for a student?", "gains": {"d4": 2},
     "answer": {"claims": [{"text": "500 rupees a year", "doc": "d4",
                            "quote": "500 rupees a year for students and 800 rupees a year for others"}]}},
    {"q": "Can I book a study room in advance?", "gains": {"d5": 2},
     "answer": {"claims": [{"text": "up to 7 days ahead, two hours at a time", "doc": "d5",
                            "quote": "up to 7 days in advance"}]}},
    {"q": "When is the library open on Saturday?", "gains": {"d1": 2},
     "answer": {"claims": [{"text": "9 am to 5 pm at the weekend", "doc": "d1",
                            "quote": "Weekend hours are 9 am to 5 pm"}]}},
    {"q": "How do I renew a book?", "gains": {"d2": 2, "d3": 1},
     "answer": {"claims": [{"text": "twice, unless someone reserved it", "doc": "d2",
                            "quote": "Renewals are allowed twice unless another member has reserved the item"}]}},
    {"q": "Do you accept old magazines?", "gains": {"d6": 2},
     "answer": {"claims": [{"text": "no, magazines are not accepted", "doc": "d6",
                            "quote": "does not accept donations of textbooks older than ten years, magazines"}]}},
    {"q": "Can I get a refund of the membership fee?", "gains": {}, "answer": None},
]


def evaluate(index, golden, k=3):
    rows = []
    for item in golden:
        ranked = index.rank(item["q"], k=k)
        check = check_answer(item["answer"], CORPUS)
        rows.append({
            "q": item["q"],
            "ranked": ranked,
            "recall@1": recall_at_k(ranked, item["gains"], 1),
            "recall@k": recall_at_k(ranked, item["gains"], k),
            "precision@k": precision_at_k(ranked, item["gains"], k),
            "mrr": reciprocal_rank(ranked, item["gains"]),
            "ndcg@k": ndcg_at_k(ranked, item["gains"], k),
            "check": check,
            "answerable": bool(item["gains"]),
        })
    answerable = [r for r in rows if r["answerable"]]
    unanswerable = [r for r in rows if not r["answerable"]]

    def mean(key):
        values = [r[key] for r in answerable if r[key] is not None]
        return sum(values) / len(values) if values else 0.0

    claims = sum(r["check"]["claims"] for r in rows)
    valid = sum(r["check"]["valid"] for r in rows)
    return {
        "rows": rows,
        "recall@1": mean("recall@1"),
        "recall@k": mean("recall@k"),
        "precision@k": mean("precision@k"),
        "mrr": mean("mrr"),
        "ndcg@k": mean("ndcg@k"),
        "citation_validity": valid / claims if claims else 1.0,
        "grounded": sum(1 for r in rows if r["check"]["grounded"]) / len(rows),
        "abstained_correctly": all(r["check"]["abstained"] for r in unanswerable),
        "missed": [r["q"] for r in answerable if r["recall@k"] == 0],
    }


def gate(report, min_recall=0.9, min_citation=1.0, min_grounded=0.85):
    """Retrieval first. A grounded answer over a chunk that never arrived is still wrong."""
    reasons = []
    if report["recall@k"] < min_recall:
        reasons.append("recall@k %.2f below %.2f" % (report["recall@k"], min_recall))
    if report["citation_validity"] < min_citation:
        reasons.append("citation validity %.2f below %.2f" % (report["citation_validity"], min_citation))
    if report["grounded"] < min_grounded:
        reasons.append("grounded %.2f below %.2f" % (report["grounded"], min_grounded))
    if not report["abstained_correctly"]:
        reasons.append("answered a question the corpus cannot answer")
    return {"pass": not reasons, "reasons": reasons}


def show(name, report):
    print("\n== %s" % name)
    print("%-46s %5s %5s %5s %5s  %s" % ("question", "r@1", "r@k", "mrr", "ndcg", "retrieved"))
    for row in report["rows"]:
        fmt = lambda v: "  -  " if v is None else "%.2f " % v
        print("%-46s %s%s%s%s  %s" % (row["q"][:46], fmt(row["recall@1"]), fmt(row["recall@k"]),
                                      "%.2f " % row["mrr"], "%.2f " % row["ndcg@k"], ",".join(row["ranked"])))
    print("means: recall@1 %.2f  recall@k %.2f  precision@k %.2f  mrr %.2f  ndcg@k %.2f"
          % (report["recall@1"], report["recall@k"], report["precision@k"], report["mrr"], report["ndcg@k"]))
    print("answers: citation validity %.2f  grounded %.2f  abstained on the unanswerable %s"
          % (report["citation_validity"], report["grounded"], report["abstained_correctly"]))
    if report["missed"]:
        print("never retrieved: %s" % "; ".join(report["missed"]))
    verdict = gate(report)
    print("gate: %s%s" % ("pass" if verdict["pass"] else "FAIL", "" if verdict["pass"] else " (" + "; ".join(verdict["reasons"]) + ")"))


if __name__ == "__main__":
    print("corpus: %d chunks, golden set: %d questions (%d unanswerable)"
          % (len(CORPUS), len(GOLDEN), sum(1 for g in GOLDEN if not g["gains"])))
    show("keyword only", evaluate(Index(CORPUS), GOLDEN))
    show("with suffix stripping and synonyms", evaluate(Index(CORPUS, expand=True), GOLDEN))
