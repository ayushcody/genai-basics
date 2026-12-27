# 14. Capstone: design, build and ship a small GenAI app

This chapter ties chapters 1 to 13 together. You will plan a small project end to end: a **document Q&A assistant** that answers questions about a folder of your own notes or PDFs, cites where each answer came from, and never takes an action on its own. It is small enough to finish in a weekend and covers most of what this guide taught.

You do not have to build this exact app. Replace "notes" with course material, a product manual, or a policy document. The steps are the same.

## Step 1: Write down what "good" means first

Before any code, write five to ten real questions you want the app to answer, with the answer you expect and the source passage. This is your golden dataset from chapter 5. It will be your only way to tell whether a change helped or hurt.

Include some questions the documents cannot answer. The right behavior for those is "I could not find that", not a confident guess.

## Step 2: Build the simplest pipeline

Follow chapter 3 and `examples/01-foundations/simple_rag.py`:

1. Split documents into chunks with a little overlap.
2. Embed each chunk (chapter 9) and store the vectors.
3. At question time, embed the question, retrieve the top few chunks, and put them in the prompt.
4. Tell the model to answer only from the provided passages and to say so when they do not contain the answer.
5. Return the answer together with the chunk sources.

Run your golden questions. Write down the score. This is your baseline.

## Step 3: Improve one thing at a time

Change a single variable, rerun the eval, and keep the change only if the score improves.

| Symptom | Likely cause | Try |
| --- | --- | --- |
| Right passage never retrieved | Chunks too big or too small, or exact terms missed | Adjust chunk size; add keyword search with reciprocal rank fusion (`examples/02-going-further/embedding_search.py`) |
| Right passage retrieved, wrong answer | Prompt or model | Tighten instructions; add a "quote the passage" step; try a stronger model |
| Confident answers to unanswerable questions | No refusal rule | Add an explicit "say when you do not know" instruction and test cases for it |
| Slow or expensive | Too many chunks, big model for easy work | Retrieve fewer chunks; route simple questions to a cheaper model (chapter 8) |

## Step 4: Make it safe

- **Treat documents as untrusted input.** A document can contain text that tries to give the model instructions. Keep your rules in the system prompt, and keep retrieved text clearly marked as data.
- **Give it no powers it does not need.** This app only reads. If you later add tools, put a policy check before every call (chapter 12, `examples/02-going-further/tool_policy.py`).
- **Keep keys out of the code and the repo** (chapter 10). Load them from the environment and add your env file to `.gitignore`.

## Step 5: Make it production-shaped

Apply the habits from chapter 10:

- Put the model name in configuration, not in code, because models retire (chapter 8).
- Retry transient errors with backoff (`examples/02-going-further/retry_with_backoff.py`).
- Stream the answer so the first words appear quickly.
- Log each request: question, retrieved sources, token counts, latency. Do not log secrets.
- Set a spending limit and an alert in your provider account.

## Step 6: Ship and keep checking

A small deployment is enough: a command-line script, a simple web page, or a chat bot. Then keep the loop going:

1. Save real questions users ask, especially the ones it got wrong.
2. Add them to the golden dataset.
3. Rerun the eval before every change, and whenever a model or price changes.

## Stretch ideas

- Accept images or PDFs of scanned pages using chapter 13's extract, validate and retry loop.
- Add a voice front end (chapter 11) and watch the latency budget.
- Try a reasoning model for the hardest questions only, and compare cost against accuracy on your eval.
- Write a short README with your eval scores. A project that shows its measurements stands out in an interview.

## Checklist

- [ ] Golden questions written, including ones with no answer
- [ ] Baseline score recorded
- [ ] Answers cite their sources
- [ ] Refuses when the documents do not say
- [ ] Retrieved text treated as untrusted
- [ ] Model name and keys come from configuration
- [ ] Retries, logging and a spending limit in place
- [ ] Eval rerun after every change

If you can tick every box, you have built a small system the way real teams build them, and you understand why each part is there.
