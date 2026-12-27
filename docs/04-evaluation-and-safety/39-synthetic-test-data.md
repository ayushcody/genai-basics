# 39. Synthetic test data: cases you did not think of

Chapters 25, 32 and 34 all measure against a golden set, and all of them quietly assume you have one. In practice the set is twenty questions one person wrote in an afternoon, it covers the cases that person had in mind, and it stops growing the week after launch.

This chapter is about growing it: generating candidates from your own corpus, then filtering them hard enough that what survives is worth scoring against.

## Why hand-written runs out

A hand-written set is a memory of the bugs you have already met. That makes it a good regression floor and a bad coverage map:

- It clusters on the intents the author knew about.
- It is written in the author's phrasing, which is rarely the user's.
- It cannot exceed the author's imagination about what a user might ask.

`examples/04-evaluation-and-safety/synthetic_cases.py` makes the gap concrete: four hand-written cases over a six document corpus touch four documents and four intents. Forty generated candidates, after filtering, touch five and five, with more cases per intent.

## Generate wide

Four sources, cheapest first:

- **Templates over the corpus.** One template per intent, slots filled from the entities in your documents: `how long does delivery to {city} take`. Boring, cheap, and it finds the questions you forgot to ask.
- **Your own logs.** Real questions with the answer a human gave. The best source, and the one with privacy work attached (chapter 31).
- **A model, then verify.** Ask a model for questions grounded in a specific document, and keep only the ones whose answer you can check against that document. Generation is easy; verification is the work.
- **Mutations of existing cases.** Swap an entity, negate a condition, add a second question to a single question case. This is how you get the two-part questions that break single-pass retrieval (chapter 20).

## Filter hard

Generation produces volume, and volume is not value. The example runs a funnel and reports every stage, because a silent filter is a bug you will find a month later:

| Stage | Cases |
| --- | --- |
| generated | 40 |
| answerable from the corpus | 18 |
| no leaked answer | 17 |
| not a duplicate | 13 |
| intent balance | 13 |

What each filter is for:

- **Answerable.** Every content word of the question should exist in the corpus, or be a slot value the corpus answers generically. Twenty-two candidates failed here, and the failures are informative: "when will my order reach Bengaluru" asks about a city the delivery document never mentions by name, so nothing in the corpus can answer it. A case your corpus cannot answer measures your retrieval on an impossible question.
- **No leaked answer.** If the question contains the answer's own number, a keyword match scores as a pass. "Can I return after 15 days" is a fine user question and a worthless test case when the document says fifteen days.
- **Not a duplicate.** Token-set Jaccard similarity at 0.8 against everything already kept, including the hand-written set. Four near-duplicates went, and each one would have counted twice in your average.
- **Intent balance.** A cap per intent. Without it, the easiest template produces most of the set and your score becomes a measurement of that template. Warranty still ends with five of thirteen cases here, which is a warning, not a pass.

## Review a sample, on a stride

Somebody has to read some of it. Two rules keep that affordable and honest:

- **Fixed stride, not best-looking.** Every third kept case, whatever it says. Picking the interesting ones tells you about your taste, not the set.
- **Report the load.** Five of thirteen kept cases sampled means a reviewer reads five. Say the number out loud, because a generation pipeline whose review cost nobody budgeted is a pipeline that stops being reviewed.

What the reviewer is looking for is not "is this a good question" but "is this a question a user would ask, and does the corpus actually answer it". Both are things a filter can only approximate.

## Three traps

1. **Tuning on what you generated.** If the same pipeline writes the cases and the prompt is adjusted until they pass, you have measured your template. Keep the hand-written set out of the loop and treat it as the regression floor.
2. **Contamination.** Generated cases are cheap enough to end up in a fine-tuning set, and a case used for training cannot evaluate. Tag the origin of every case and never train on the eval split.
3. **Inherited gaps.** A generated set inherits the corpus's blind spots and the template's phrasing. It is wider than your hand-written set, not better than it. If the corpus is wrong, you now have thirteen confident cases testing the wrong fact.

## What the numbers are worth

A generated set changes what you can say. Before, "we tested twenty questions we wrote". After, "we tested thirteen generated cases across five intents plus four hand-written ones, and a human read five of them". The second sentence is not a benchmark either, and it is a lot harder to fool yourself with.

## Try it

`examples/04-evaluation-and-safety/synthetic_cases.py` runs offline. Add a document to `CORPUS` and watch the answerable count rise. Raise `per_intent_cap` to 10 and see the intent balance stage stop doing anything. Set `duplicate_at` to 0.5 and watch the set collapse, which is what an over-eager filter looks like from the inside.

## Check yourself

1. Why is a case that contains its own answer worthless as a test, even though it is a realistic user question?
2. Your funnel drops 30 of 40 candidates. Is that a problem with the generator, the corpus, or the filters?
3. What does the hand-written set do that the generated set cannot, and why keep both?
4. A reviewer reads every third case and finds two bad ones. What do you change first: the generator or the filters?

## Sources (checked 25 December 2026)

- Self-Instruct: Aligning Language Models with Self-Generated Instructions (arxiv.org/abs/2212.10560): generating instruction data from a small seed set, and the filtering and deduplication steps that make the output usable.
- OWASP Gen AI Security Project, LLM Top 10 (genai.owasp.org/llm-top-10/): the data handling risks that apply when real logs become test cases.
