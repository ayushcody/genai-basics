# 9. Embeddings and search: how machines compare meaning

Chapter 3 used embeddings inside RAG without stopping to explain them. This chapter slows down on that one idea, because it shows up everywhere: search, recommendations, clustering, deduplication and retrieval for agents.

## What an embedding is

An embedding is a list of numbers (a vector) that represents a piece of text. A model produces it so that texts with similar meaning end up with vectors that point in similar directions. "How do I reset my password?" and "I forgot my login" should land close together. "Best pizza in Pune" should land far from both.

You never read the numbers. You only compare them.

## Comparing vectors: cosine similarity

The standard comparison is cosine similarity: the cosine of the angle between two vectors.

- 1.0 means they point the same way (very similar)
- 0 means they are unrelated
- negative values mean they point in opposite directions

```
cosine(a, b) = (a . b) / (|a| * |b|)
```

If vectors are normalised to length 1, cosine similarity is just the dot product. Many vector databases rely on this.

## Semantic search in four steps

1. Split your documents into chunks (chapter 3 covers chunk size).
2. Embed every chunk once and store the vectors.
3. At query time, embed the query with the same model.
4. Return the chunks with the highest cosine similarity.

Always use the same embedding model for documents and queries. Vectors from different models are not comparable.

## Why not just keyword search?

Keyword search matches words. It misses synonyms ("car" vs "automobile") and finds false matches when a word has two meanings. Embeddings handle both better. But embeddings can miss exact strings such as error codes, product IDs and names, where keyword search is perfect.

That is why many production systems use **hybrid search**: run both, then merge the rankings. A common merge method is reciprocal rank fusion, where each result scores `1 / (k + rank)` in each list and the scores are added.

## Common mistakes

- **Chunks too big.** One vector for a whole page blurs several topics together.
- **Chunks too small.** A single sentence loses the context needed to match.
- **Changing the embedding model without re-embedding.** Old and new vectors do not mix.
- **Never measuring.** Build a small set of real questions with known right chunks and check how often the right chunk appears in the top 3 (chapter 5). That number tells you whether a change helped.

## Try it

`examples/02-going-further/embedding_search.py` implements this whole pipeline with no API key and no network. It uses a deliberately simple stand-in for the embedding model (word counts), so you can see the mechanics: vectors, cosine similarity, ranking, and reciprocal rank fusion. Swap the `embed` function for a real model and the rest stays the same. Note that the stand-in only matches shared words, so it will not catch synonyms. That gap is the reason real embedding models exist.

## Check yourself

1. Why must the query and documents use the same embedding model?
2. A user searches for error code "E4021" and gets irrelevant results from your embedding search. What would you add?
3. How would you measure whether a new chunk size improved retrieval?
