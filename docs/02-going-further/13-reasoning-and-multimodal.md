# 13. Reasoning models and multimodal inputs

Chapters 1 to 12 mostly treated a model as a box that takes text and returns text in one pass. Two things break that picture: models that think before they answer, and models that read more than text. This chapter covers both, and when each is worth paying for.

## Reasoning models: thinking before answering

A **reasoning model** is trained to work through a problem in a hidden scratchpad before it writes the final answer. Chapter 2 showed chain-of-thought prompting, where you ask the model to reason step by step. A reasoning model does that on its own, without being asked.

What this changes in practice:

- **You pay for thinking tokens.** The scratchpad is billed as output tokens even when you never see it. A short question can cost many times more than the visible answer suggests.
- **Latency goes up.** The first visible token arrives after the thinking finishes, which can take seconds to minutes on hard problems.
- **Quality goes up on multi-step problems**: math, code with several moving parts, planning, and tasks with many constraints. It barely helps on lookup, rewriting, or classification.

Most providers expose a dial for this, often called reasoning effort or a thinking budget. Low settings are close to a normal model. High settings let the model spend a lot more tokens on one request.

### Prompting a reasoning model

Several habits from chapter 2 flip:

1. **State the goal and the constraints, not the steps.** "Think step by step" is redundant and can make the answer worse.
2. **Fewer examples.** One or two clean examples are enough; long few-shot lists can pull the model toward copying them.
3. **Say what a good answer looks like**: format, length, what to do when information is missing.
4. **Do not ask it to show its hidden reasoning.** Ask for a short justification in the answer instead, and verify the answer with an eval.

### When to use one

| Situation | Use a reasoning model? |
| --- | --- |
| Extract fields from a document | No, a cheap model is faster and as accurate |
| Summarize a meeting | No |
| Debug a failing test across several files | Yes |
| Plan a multi-step agent task (chapter 4) | Yes for the planner, a cheap model for the steps |
| Check another model's work (chapter 5, LLM-as-judge) | Often yes |

This is the routing idea from chapter 8: a reasoning model plans and checks, a cheap model does the routine steps. Measure it with your own eval suite before paying for the higher tier.

## Multimodal inputs

A **multimodal** model accepts more than text: images, PDFs, audio, and in some models video. The model turns each of these into tokens, and then everything works as before.

Common uses:

- **Documents**: read an invoice, a form, or a chart and return structured JSON (chapter 10 covers structured output).
- **Screenshots**: describe a UI, find an error message, or compare two versions.
- **Audio**: transcribe and summarize a call. Chapter 11 covers the speech pipeline when you need low latency instead of a one-shot summary.
- **Photos**: classify or describe, for example sorting product images.

### Costs and limits

Images and audio are billed in tokens like text, but they are not small. A large image can cost the same as several pages of text, and a long audio file costs more still. Three habits keep this under control:

- Downscale images to what the task needs. Reading a chart rarely needs a 12 megapixel photo.
- Send only the pages of a PDF you need. Retrieval (chapter 3) works for documents too: find the relevant page first, then send it.
- Check the provider's current pricing and size limits before you design around them, as chapter 8 recommends for all prices.

### Failure modes to test for

- **Small text and dense tables** are read less reliably than clean paragraphs. Evaluate on your real documents, not on a clean sample.
- **Numbers are easy to misread.** For anything financial, extract the numbers and validate them with code, such as checking that line items add up to the total.
- **Prompt injection hides in images too.** Text inside an uploaded image is untrusted input just like text in a web page. Chapter 12's rule applies: the model's output can request an action, but a policy check decides whether it runs.

## A small pattern: extract, validate, retry

For document extraction, a simple loop works well:

1. Send the image or PDF page with a schema (chapter 10) and ask for JSON.
2. Validate the JSON with code: required fields present, dates parse, totals add up.
3. If validation fails, send the errors back once and ask for a corrected version.
4. If it still fails, route the document to a human instead of guessing.

The model does the reading. Your code decides what is trusted. `examples/02-going-further/extract_validate.py` is a small offline version of this loop.

## Key takeaways

- A reasoning model trades cost and latency for accuracy on multi-step problems. Use it where the task needs it, not everywhere.
- Prompt it with goals and constraints, not step-by-step instructions.
- Multimodal inputs become tokens and cost real money. Shrink and select before sending.
- Validate extracted data with code, and treat content inside images as untrusted.
