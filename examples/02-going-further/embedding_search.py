"""Embedding search without an API: vectors, cosine similarity, hybrid ranking. (Chapter 9)

Shows: the mechanics of semantic search. The embed() function here is a simple
word-count stand-in so the script runs offline with no key. Replace it with a
real embedding model call and the rest of the code is unchanged.

Run:
    python embedding_search.py
"""

import math
import re
from collections import Counter

DOCS = [
    "The library is open from 9 am to 6 pm on weekdays.",
    "Students can borrow up to 5 books for two weeks.",
    "Late returns are charged 10 rupees per day.",
    "The cafeteria serves lunch from 12 pm to 3 pm.",
]


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def embed(text, vocab):
    """Stand-in embedding: word counts over a fixed vocabulary."""
    counts = Counter(tokenize(text))
    return [counts.get(word, 0) for word in vocab]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0


def vector_rank(query, docs):
    """Return doc indices ranked by cosine similarity to the query."""
    vocab = sorted({w for d in docs for w in tokenize(d)} | set(tokenize(query)))
    q = embed(query, vocab)
    scored = [(cosine(q, embed(d, vocab)), i) for i, d in enumerate(docs)]
    return [i for score, i in sorted(scored, key=lambda s: (-s[0], s[1])) if score > 0]


def keyword_rank(query, docs):
    """Return doc indices ranked by how many query words they contain."""
    q = set(tokenize(query))
    scored = [(len(q & set(tokenize(d))), i) for i, d in enumerate(docs)]
    return [i for score, i in sorted(scored, key=lambda s: (-s[0], s[1])) if score > 0]


def reciprocal_rank_fusion(rankings, k=60):
    """Merge several ranked lists: each item scores 1 / (k + rank) per list."""
    scores = {}
    for ranking in rankings:
        for rank, idx in enumerate(ranking, start=1):
            scores[idx] = scores.get(idx, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=lambda i: (-scores[i], i))


def search(query, docs=DOCS, top_k=2):
    fused = reciprocal_rank_fusion([vector_rank(query, docs), keyword_rank(query, docs)])
    return [docs[i] for i in fused[:top_k]]


if __name__ == "__main__":
    for q in ["when is the library open", "how many books can I borrow"]:
        print(f"Q: {q}")
        for hit in search(q):
            print(f"  - {hit}")
