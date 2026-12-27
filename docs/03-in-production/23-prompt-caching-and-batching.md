# 23. Prompt caching and batching: paying less for the same tokens

Chapter 10 was about the bill and chapter 19 was about not sending tokens you do not need. This chapter is about the tokens you do need, and paying less for them. There are two standard ways: reuse a prefix that does not change, and move work that can wait into a batch queue. Both are priced, both have a break-even point, and both are decided by how you lay out a request.

## A cache is key-value state, matched from the start

Prompt caching stores the model's intermediate state for a prefix, not the text. A later request gets a hit only if its prefix is identical from the first token, so the match is exact and positional.

- **Anthropic**: opt in with `cache_control`; the cached prefix covers `tools`, `system` and `messages`, in that order, up to the marked block. Default lifetime is 5 minutes, refreshed free on each use, with a 1-hour option. The minimum length depends on the model: 512 tokens on the newest, 1,024 on several current ones, up to 4,096 on older or smaller ones.
- **OpenAI**: on by default for supported models, with implicit or explicit breakpoints. The minimum is 1,024 tokens for GPT-5.6 and later, hits are reported in `cached_tokens` rounded down to a multiple of 128, and the default write lifetime is 30 minutes with a 12-hour option in the Responses API.

Both providers keep a cache per organisation, and a hit needs the request to land on a machine holding that entry, which is why OpenAI offers `prompt_cache_key` for traffic that shares prefixes.

## Layout decides the hit rate

Put the part that never changes first: instructions, tool definitions, few-shot examples, the long document. Put the part that changes last: the user's question, the timestamp, the session id.

One volatile field above the stable block costs you every hit. The classic bug is a date, a request id or "current user: X" near the top of the system prompt, which makes every request differ by token forty. A slightly longer stable prefix also beats a shorter one that never reaches the minimum: 900 tokens never caches, 1,100 does, and with a decent hit rate the longer prompt is cheaper.

## The write premium against the read discount

Caching is not free. The request that writes the entry pays more than a normal input token.

| | Write | Read |
| --- | --- | --- |
| Anthropic, 5-minute TTL | 1.25x base input | 0.1x |
| Anthropic, 1-hour TTL | 2x base input | 0.1x |
| OpenAI GPT-5.6 and later, 30 minutes | 1.25x | 0.1x |
| OpenAI GPT-5.6 and later, 12 hours | 2.5x | 0.1x |

A few current models sit below the 0.1x read rate, down to 0.025x or 0.05x, and OpenAI's batch rates are half its standard rates. The shape is the same everywhere: pay once to write, pay little to read, and pay full price on any request that misses.

## Break-even in one line

Send the same prefix `K` times, let `w` be the write multiplier, `r` the read multiplier and `h` the share of the later requests that hit. Caching is cheaper when

    w + (K - 1) * (h * r + (1 - h)) < K

With every request hitting, that reduces to `K > (w - r) / (1 - r)`. At a 1.25x write and a 0.1x read, the answer is two uses: the second request already pays for the write. At a 2x write it is three.

Solving for the hit rate instead is more useful in practice:

    h > (w - 1) / ((K - 1) * (1 - r))

At ten requests and a 1.25x write, you break even if 3.1 percent of the later requests hit. At a 2x write you need 12.4 percent. That is the argument for the long TTL: a 5-minute cache survives a conversation, so writing it is nearly always worth it; a 1-hour cache at double the write cost is for a prefix reused across gaps, and it needs a real hit rate.

A worked case. A 20,000-token prefix at $3 per million input tokens, sent ten times, every request hitting. Uncached: 10 × 20,000 × $3/1M = $0.60. Cached: (1.25 + 9 × 0.1) × 20,000 × $3/1M = 2.15 × $0.06 = $0.129. About 78 percent less, for reordering the prompt.

## Batching, when the answer can wait

- **Anthropic Message Batches**: 50 percent off, most batches finish inside an hour, the batch expires after 24 hours, up to 100,000 requests or 256 MB, and results are kept for 29 days.
- **OpenAI Batch API**: 50 percent off standard rates, with a completion window in hours.

The discounts stack with caching, so a batched job over a cached prefix pays the batch rate on the read too. The cost is operational: a second code path, polling, partial failures, results out of order, a reconciliation step. Below a few hundred requests the engineering time costs more than the discount.

## What not to do

- Do not cache a prefix you send once. You paid the write premium for nothing.
- Do not cache keys, tokens or anything you would not put in a log.
- Do not batch an interactive turn. A 24-hour ceiling on a user waiting for an answer is not a discount.
- Do not assume a hit on a prefix below the model's minimum length, however stable it is.

## Try it

`examples/03-in-production/prompt_cache.py` runs offline. `layout()` moves the volatile fields after the stable block and marks one cache breakpoint; `cost_model()` prices a prefix with and without caching and returns the saving; `break_even_hit_rate()` gives the `h` above; `choose_route()` picks synchronous or batch from request count and deadline. The demo fixes a prompt whose timestamp sat above the instructions (no hits), prices the 20,000-token example, and routes two thousand requests with a six-hour deadline to the batch.

## Check yourself

1. Why does a timestamp at the top of a system prompt cost more than the tokens it contains?
2. With a 2x write and a 0.1x read, how many uses does a cached prefix need before it beats not caching at all?
3. You have 300 requests and the answers are needed in twenty minutes. Which route, and why?

## Sources (checked 15 December 2026)

- Anthropic, "Prompt caching": `cache_control`, the 5-minute and 1-hour lifetimes, 1.25x and 2x writes, 0.1x reads, per-model minimum length, tools/system/messages prefix order (docs.claude.com/en/docs/build-with-claude/prompt-caching)
- Anthropic, "Batch processing": 50 percent discount, 100,000 requests or 256 MB, 24-hour expiry, 29-day result retention (docs.claude.com/en/docs/build-with-claude/batch-processing)
- OpenAI, "Prompt caching": 1,024-token minimum for GPT-5.6 and later, 1.25x writes at 30 minutes and 2.5x at 12 hours, 0.1x reads, 128-token reporting, `prompt_cache_key` (developers.openai.com/api/docs/guides/prompt-caching)
- OpenAI API pricing: batch rates at half of standard, cached-input and cache-write rates (developers.openai.com/api/docs/pricing)
