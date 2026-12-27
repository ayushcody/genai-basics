# 20. Agentic RAG: search as a tool, with citations you can check

Chapter 3 built the standard pipeline: embed the question, fetch the top few chunks, answer from them. It works for one clear question. It falls apart on the questions people actually ask, which usually need two lookups and a comparison.

## Where one-shot RAG breaks

- **Multi-part questions.** "Can I still get a refund after 40 days, and does it cover the add-on course?" needs two different documents. One retrieval pass returns a blend that supports neither half cleanly.
- **Follow-ups.** "And the add-on?" has no keywords of its own. Embedded on its own it retrieves noise.
- **Multi-hop.** The second lookup depends on the first answer, which you do not have yet.
- **No answer exists.** Retrieval always returns its top few chunks. A model handed them will often answer anyway.

**Agentic RAG** treats retrieval as a tool the model calls in a loop, instead of a step that happens once.

## The loop

1. **Plan.** Split the question into sub-questions that can each be answered from one passage.
2. **Search** for each sub-question, separately.
3. **Judge the evidence.** Does what came back actually answer this sub-question?
4. **Refine.** Rewrite the query with vocabulary from the best result and search again.
5. **Answer only what is supported**, with a quote per claim.
6. **Verify** the quotes in code, then return.

Bound it. A maximum number of rounds, a maximum number of retrieval calls, and a token budget per question. Two rounds over three sub-questions is already six model calls; a loop without limits is how a support bot costs more than the support.

## Decompose, then rerank

Decomposition does the heavy lifting. A 2026 paper on attributable RAG (answers that carry quotes) splits questions into atomic sub-questions, with entity resolution as the hard part: turning "the voice artist of the girl mammoth in Ice Age" into a name before searching for it. They also report the fix for a problem you will meet: retrieval pulled in by a broad question makes the model over-cite, and a **reranker** that scores candidates against each sub-question prunes the distractors.

So the order is: decompose, retrieve a wide candidate set, rerank it per sub-question, and generate from the few survivors. That is chapter 3's knob list, applied per sub-question instead of once.

## Citations you can check

Ask for a quote, not just a document id. Then check it in code:

```
claim: "Annual plans can be refunded within 45 days of the purchase date." [refunds]
check: does that sentence appear in the chunk tagged refunds?
```

This is cheap, deterministic, and catches the most common citation failure: a real document id attached to a sentence the document does not contain. If the quote fails, drop the claim or say you do not know. Do not let the model repair it silently; a repaired citation is a confident wrong answer with a reference number.

## "I do not know" is a feature

Put a threshold on retrieval support. If nothing clears it, abstain, and say what you would need. Abstention is measurable: on a golden set (chapter 5) include questions the corpus cannot answer, and count how often the system says so. A system that never abstains is usually wrong somewhere and hiding it.

## What it costs

Each round is another model call and another retrieval, and the loop re-sends context each time. Keep the retrieved passages short, cache sub-question results, and prefer one decomposition over repeated replanning for short questions. Log calls per question: if the average is climbing, the decomposition is probably too fine.

## Measure it in three places

- **Retrieval**: did the right chunk appear at all (chapter 9).
- **Attribution**: what share of sentences carry a quote that verifies against its source.
- **Answer**: does it match the golden answer, and does it abstain on the unanswerable ones.

The middle number is the one agentic RAG buys you, and the one you can compute without a model judging itself.

## Try it

`examples/03-in-production/agentic_rag.py` runs offline with a small policy corpus. It decomposes a two-part refund question, searches and reranks per sub-question, answers with a quote from each document, and verifies the quotes. It also shows a fabricated quote being caught, and a question about gift cards abstaining instead of guessing.

## Check yourself

1. Why does one retrieval pass fail a question with two parts?
2. What can code check about a citation that a model cannot be trusted to check about itself?
3. Your system never says "I do not know". What does that tell you?

## Sources (checked 13 December 2026)

- "Faithful in Steps: Improving Generalization and Citation in RAG via Query Decomposition", arXiv 2611.15538, November 2026: atomic sub-questions, entity resolution, reranker pruning to reduce over-citation (arxiv.org/html/2611.15538)
- Retrieval basics: chapters 3 and 9 of this guide
