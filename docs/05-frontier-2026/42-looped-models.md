# 42. Looped models: depth without more parameters

For as long as anyone has been counting, a model's depth was its layer count, and its layer count was its size. Deeper meant more weights, more memory, more to download. December 2026 broke the link in the open-weights world: Z.ai's GLM-5.4 stores 78 decoder layers and executes 106.

The 28 layers in the middle of the model run twice. A token goes through the prelude once, the loop block twice, the coda once. The checkpoint holds one copy of those 28 layers, and the compute path goes through them two times.

## The arithmetic

GLM-5.4's layout, from the vLLM day-zero writeup:

| Region | Layers | Stored | Executed |
| --- | --- | --- | --- |
| Prelude | 0 to 25 | 26 | 26 |
| Loop block | 26 to 53 | 28 | 56 |
| Coda | 54 to 77 | 24 | 24 |
| Total | | 78 | 106 |

754 billion parameters in total, about 32 billion active per token, a mixture of experts with 256 routed experts plus one shared and top-8 routing, and a one million token context. Same parameter count as a 78 layer model, roughly 36 percent more compute per token than one.

That is the trade in one sentence: **looping buys depth with compute instead of memory.** Parameters set what you have to store and download. Executed layers set how much arithmetic each token costs. Looping lets a lab sell you the second without charging you for the first.

## Why it works at all

Depth is not free to train. A 106 layer model trained from scratch is harder to keep stable than a 78 layer model, and every extra layer is another set of weights to learn. Looping gets extra passes through the same weights, which is a much cheaper thing to ask for.

Two mechanics make it behave rather than collapse:

- **A gate per cycle.** Each time the residual stream enters a region, a small gate computes a scale from the current state, and the cycle's output is mixed back in. Without something like this, running the same block twice tends to amplify whatever the first pass produced.
- **The second pass inherits the first pass's attention decisions.** GLM-5.4 uses sparse attention with an indexer that picks the 2,048 most relevant earlier tokens per query. The second cycle runs no indexer at all: it reuses the first cycle's selection, attending over the first pass's key and value at those positions plus a sliding window of the most recent 128 tokens of its own.

That last detail is the one to remember, because it answers the obvious objection. If a layer runs twice, does the KV cache double? Not here. The second pass sees the whole context through the first pass's selection, and keeps only 128 tokens of its own state. The merge happens in the compressed latent space before the up-projection, so the projection runs once.

## What it means if you are building

Three practical consequences, none of them about architecture trivia:

1. **Parameters stopped predicting speed.** A model with fewer weights can be slower per token than a bigger one, because what costs time is executed layers and active parameters. Read the model card for executed depth and active parameter count, not just the headline size.
2. **Storage and serving costs came apart.** A 754B model with 32B active is cheap to run per token relative to its size, which is why the open-weight releases this month undercut closed prices so sharply. Chapter 18's fit arithmetic still applies to weights; the per-token cost now depends on the active path.
3. **Price per task, not per token.** With reasoning models, loops, and multi-pass decoding all in play, the only number that compares two models honestly is what a finished task costs (chapter 28). A token price is an input to that calculation, not the answer.

## What it does not mean

- **Not free intelligence.** Extra passes are extra compute. The same money buys a bigger model with one pass.
- **Not new knowledge.** The weights are unchanged between passes. Looping changes how hard the model thinks, not what it has read.
- **Not universal.** It is one lab's bet, shipped this month, and the smaller looped models released alongside it (a 3B dense model, a 4B edge model) suggest the idea travels down as well as up. It is early, and the benchmark numbers are the lab's own.

## Try it

`examples/05-frontier-2026/looped_block.py` runs offline. It takes a layer layout and computes stored layers, executed layers, parameter count, FLOPs per token and KV bytes for a context, then compares a looped model against a stacked model with the same executed depth. Change `cycles` from 2 to 3 and watch compute rise while parameters do not move; remove the sliding window and watch KV grow.

## Check yourself

1. A model has 78 stored layers and executes 106. What did the lab save, and what did it spend?
2. Why does the second pass not need its own indexer?
3. You are choosing between a 400B dense model and a 754B mixture with 32B active. What do you need to know before comparing their prices?
4. What would make looping a bad deal for a latency-sensitive product?

## Sources (checked 27 December 2026)

- vLLM, "GLM-5.4 on vLLM: Day-0 Support for Large Looped Model" (23 December 2026): the 26 plus 28 twice plus 24 layout, 78 stored and 106 executed layers, the per-cycle gate, the reused top-k index and the 128 token window bank, the latent-space merge, 754B total and about 32B active parameters, MXFP8 weights (vllm.ai/blog/2026-12-23-glm54-day0)
- Z.ai GLM-5.4 open weights on Hugging Face, as reported in December 2026 roundups: 780 GB of weights, the GLM-5.4 licence
- Chapter 18 and chapter 28 of this guide: the fit arithmetic for open weights, and cost per task as the only honest comparison
