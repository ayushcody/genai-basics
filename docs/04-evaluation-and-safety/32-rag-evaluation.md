# 32. Evaluating retrieval: recall, ranking and grounded answers

A RAG app can pass its answer eval while its retriever is broken. The model answers from what it already knew, the answer reads well, the score is high, and the chunk that would have made it correct never reached the context at all. Chapter 5 covered evaluation in general and chapter 25 covered agents. This chapter is the part that is specific to retrieval, and it is the part most projects skip.

## Score the two halves separately

Two questions, two reports:

- **Retrieval:** did the chunk that answers the question arrive, and how high did it rank?
- **Answering:** given what arrived, is every claim supported by a quote from a chunk that was actually in the context?

A single end-to-end number cannot tell you which half failed, so it cannot tell you what to fix. Keep a golden set where every question carries the ids of the chunks that answer it and the answer you would accept.

## Build the golden set from the corpus, not from the model

The cheap way to build one is to generate questions from your chunks. Don't. A question written from a chunk repeats that chunk's words, so keyword retrieval scores near perfect and your users' phrasing is never tested.

Write the questions by reading the documents, and make them look like what people actually type:

- **Vocabulary the document does not use.** In `examples/04-evaluation-and-safety/rag_eval.py` the question is "When is the library open on Saturday?" and the chunk says "Weekend hours are 9 am to 5 pm". Nothing matches, and the retriever returns a chunk about donations instead.
- **Questions that need two chunks**, or one chunk plus one more to be safe.
- **Questions the corpus cannot answer.** These are how you measure abstention, and they are the ones people leave out.
- **Graded relevance, not yes or no.** 2 means this chunk answers it, 1 means related, 0 or absent means neither.

Thirty to a hundred questions is enough for a small corpus. Freeze the corpus snapshot you scored against, because a corpus that changes under a fixed golden set turns every later comparison into noise.

## The four numbers

| Metric | What it answers | When it matters |
| --- | --- | --- |
| recall@k | Share of the supporting chunks that made it into the top k | The gate. A miss here cannot be fixed later in the pipeline |
| precision@k | Share of the retrieved chunks that are relevant | Cost, latency and distraction: filler crowds the window (chapter 19) |
| MRR | 1 divided by the rank of the first relevant chunk | Position matters, because models use the start and end of a long context better than the middle (Liu et al., 2023) |
| nDCG@k | Graded gain discounted by log2 of the rank | Comparing two retrievers, or one retriever after a change |

nDCG in full, because the arithmetic is easy to get wrong. With gains of 2 for the chunk that answers and 1 for the related one, and a ranking of `[related, answer]`:

```
DCG  = 1/log2(2) + 2/log2(3) = 1.000 + 1.262 = 2.262
IDCG = 2/log2(2) + 1/log2(3) = 2.000 + 0.631 = 2.631
nDCG = 2.262 / 2.631 = 0.860
```

Swap the two and it is 1.000. A metric that rewards the ordering, not just the membership.

One detail that decides whether these numbers mean anything: **k must be the k you actually send to the model.** k chunks times chunk size is your context budget. A retriever that scores well at k=20 and is deployed at k=4 has not been measured.

## What the example shows

`examples/04-evaluation-and-safety/rag_eval.py` runs a six-chunk corpus and eight questions, once with plain keyword matching and once with suffix stripping and a small synonym map:

| Config | recall@3 | precision@3 | MRR | nDCG@3 |
| --- | --- | --- | --- | --- |
| keyword only | 0.79 | 0.69 | 0.86 | 0.77 |
| plus stripping and synonyms | 1.00 | 0.60 | 0.93 | 0.94 |

Two failures carried the first config: "Saturday" never matched "Weekend hours", and "renew" never matched "Renewals". Fixing them moved recall@3 from 0.79 to 1.00. Precision went down, from 0.69 to 0.60, because expansion also pulls in chunks that share a word and answer nothing. That is the trade, and it is why precision is a cost metric: you are paying for those chunks in tokens.

A hand-written synonym map is not a solution to retrieval. It is a demonstration that the metric moves when the retriever changes. The production answers are embeddings and hybrid search (chapter 9), a real stemmer, and reranking (chapter 20).

## Checks that need no model

Three answer checks are pure code, and they catch the failures that look fine to a skim:

- **Citation validity.** Every claim carries a quote, and the quote appears in the chunk it cites. Normalise whitespace and compare strings. In the example, one answer quotes "500 rupees a year for students and 800 rupees a year for others" when the document says 1200, and the check catches it without a judge.
- **Coverage.** Every claim carries a citation. An answer with one uncited sentence is not grounded, however true the sentence is.
- **Abstention.** On the unanswerable question, the right behaviour is "I don't know from these documents". An app that always answers scores zero here.

In the example, 8 claims are made, 7 are cited, 6 are valid, so citation validity is 0.75 and groundedness 0.75. Both numbers are wrong answers to a question you can settle with `in`.

## Judges, used honestly

Where a judge earns its place is the question a string comparison cannot answer: does this sentence follow from this chunk? Faithfulness, answer relevance and context precision are the usual three, and frameworks such as Ragas score them with a model (Es et al., 2023). Two rules keep that honest: calibrate the judge against human labels before you trust its threshold (chapter 25), and report its agreement next to the score, not just the score.

## Gate on retrieval first

`gate()` in the example refuses to pass a run whose recall, citation validity, groundedness or abstention is below its floor. That ordering is the whole point: when retrieval fails, the answer eval has nothing to say, because the model was never given the chance to be right.

Debugging order, once: retrieval, then context, then prompt, then model. Most "the model is bad at this" tickets end in the retriever.

## Traps worth naming

- Growing k until the failures disappear. You have not fixed retrieval, you have raised the bill.
- Changing chunk size and comparing recall across the change. recall@3 of 200-character chunks and recall@3 of 800-character chunks are different questions.
- One supporting chunk per question when three chunks answer it. Recall then measures luck.
- Scoring only answerable questions, then shipping an app that never says "I don't know".

## Try it

`examples/04-evaluation-and-safety/rag_eval.py` runs offline with no dependencies. It scores both retrievers, prints a per-question table, shows the two answer flaws, and prints the gate decision for each config: keyword-only fails on recall, citation validity and groundedness; the expanded config passes recall and still fails on the two planted answer flaws.

## Check yourself

1. Your end-to-end answer score is 0.82 and users complain. What is the first metric you look at, and why?
2. Why does recall@3 of 0.95 at k=3 tell you more than recall@20 of 0.99 at k=20?
3. Which of citation validity, groundedness and faithfulness can be checked without a model?
4. A generated golden set scores 0.98. What did you measure?

## Sources (checked 20 December 2026)

- Liu et al., "Lost in the Middle: How Language Models Use Long Contexts", arXiv:2307.03172 (arxiv.org/abs/2307.03172): position within a long context changes how reliably a model uses a passage.
- Es et al., "Ragas: Automated Evaluation of Retrieval Augmented Generation", arXiv:2309.15217 (arxiv.org/abs/2309.15217): model-scored faithfulness, answer relevance and context precision.
