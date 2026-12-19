# 8. The model landscape: picking models and keeping up

Chapters 1 to 7 teach skills that stay useful for years. This chapter is different: it is a snapshot of the fast-moving part, written in December 2026 and re-checked against the three pricing pages and both deprecation pages on 19 December 2026. Read it for the patterns, not just the names, because the names will be old news within months.

## Models change faster than your code

In ten days of November 2026, every major lab shipped a new flagship:

| Model | Lab | Released | Notes |
| --- | --- | --- | --- |
| Claude Fable 5.2 | Anthropic | Nov 9, 2026 | One million token context window; $8 / $40 per million input / output tokens. A restricted sibling, Mythos 5.2, shipped alongside it. |
| Gemini 4 Carbon | Google | Nov 10, 2026 | Flagship. Google also shipped the low-cost Hydrogen (Nov 12) and Gemini 4 Neon (Nov 18, $3 / $15). |
| GPT-6.2 Astra | OpenAI | Nov 17, 2026 | Flagship at $8 / $40. Its budget sibling GPT-6.2 Sol costs $2 / $10. The current flagship is gpt-6.3-astra at the same rates, listed below. |

Notice what happened to prices: the flagships converged at about $8 per million input tokens and $40 per million output, within a few benchmark points of each other. "Which model is smartest" stopped being the useful question.

## Where the lineup stands today

Checked on the three pricing pages on 19 December 2026, in US dollars per million input and output tokens:

| Tier | OpenAI | Anthropic | Google |
| --- | --- | --- | --- |
| Frontier | gpt-6.3-astra, $8 / $40 | Claude Fable 5.2, $8 / $40 | Gemini 4 Carbon, $4 / $20 |
| Mid | gpt-6.2-sol, $2 / $10 | Claude Sonnet 5.5, $2 / $10 | Gemini 4 Neon, $3 / $15 |
| Small | gpt-6-luna, $0.10 / $0.50 | Claude Haiku 5.5, $0.10 / $0.50 | Gemini 4 Hydrogen, $1.50 / $7.50 |

Two things to notice. The frontier price is the same number at two labs and a lower one at the third, so "the expensive model" is not a fixed quantity you can budget for once. And the gap between the top and bottom tier is now about eighty times per output token, which is what makes chapter 28's routing worth the code: the same workload can cost two very different amounts depending on which tier answers it.

The table hides the conditions. OpenAI's long-context rates double the input price above 272,000 tokens in a request. Anthropic's Haiku doubles its input price above 100,000 tokens. Gemini 4 Carbon and Neon are not on the free tier at all, and from 12 January 2027 cache writes on Gemini 4 models cost 1.25 times the base input rate, with explicit caching not supported on those models. Read the footnotes for the model you picked, not just the headline row.

## Pick a tier per workflow, not one model for everything

The pattern that works in practice is routing:

- A **frontier model** plans, checks work, and handles the hard steps.
- A **cheap model** does the routine steps: extraction, reformatting, classification, simple summaries.

A task that costs $40 per million output tokens on a flagship might cost $10 on a budget model at 95 percent of the quality for the easy 80 percent of the work. Chapter 5's evaluation habit is what tells you which steps actually need the expensive model.

Also budget for change. Sticker prices move in both directions, and introductory prices expire: Gemini 4 Carbon launched at $2 / $10 per million input and output tokens, doubled to $4 / $20 on 1 December 2026, and sits there today. A workflow priced on a launch offer can blow its budget a month later.

## Models retire, so do not hardcode them

Models shut down on a schedule, and the dates this chapter used to carry have started to pass:

- **11 December 2026, already past.** OpenAI shut down `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3` and `o3-pro`. The listed replacements are `gpt-6.2-sol` for the large ones, `gpt-6.1-terra` for the mini and `gpt-6-luna` for the nano. A workflow still calling `gpt-5` is failing today.
- **14 January 2027, the next one that will catch tutorials.** `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` all shut down, replaced by `gpt-6-luna`. A year-old notebook with `gpt-4o` in it stops working within a month.
- Claude Sonnet 4.5 retired on 30 November 2026. Claude Opus 4.5 was deprecated on 23 November 2026 and retires on 22 January 2027 on Anthropic-operated platforms, replaced by `claude-opus-5-5`; partner platforms like Amazon Bedrock set their own, later schedules, so check your own platform.

If a production workflow still calls one of these models after its date, it breaks. Deprecation notices name a replacement, but a replacement is not a drop-in swap: for example, OpenAI's "pro" models map to a reasoning mode (reasoning.mode: pro) on the successor in the Responses API, which changes the request shape. The API surface moves with the models, not just the model names. On 30 November 2026 OpenAI shut down its hosted evals and prompt objects, and Agent Builder with them, which is one more reason chapter 5's eval suite belongs in your own repository rather than in a vendor dashboard. On 15 December 2026 the self-serve fine-tuning API and dashboard shut down, ahead of the 6 January 2027 cutoff that had been announced; existing fine-tuned models keep serving until their base model retires, but new training jobs need a LoRA run on open weights or another provider. Chapter 6 covers that path.

The defenses are boring and effective:

1. **Keep the model name in configuration**, never scattered through code. The examples in this repo read `OPENAI_MODEL` from the environment for exactly this reason.
2. **Wrap the client** so swapping providers is a one-file change, not a rewrite.
3. **Keep your evals** (chapter 5). When a model retires, the eval suite tells you in an afternoon whether the replacement actually works for your task.

## MCP: one plug for tools

Chapter 4 showed function calling: you describe tools, the model asks to call them, your code runs them. The **Model Context Protocol (MCP)** standardizes that wiring so any agent can use any tool server without custom integration code.

The protocol is still settling. The 2026-07-28 spec revision made MCP stateless (no per-connection sessions or handshake), added a `server/discover` RPC for version and capability negotiation, and moved long-running tasks into an official extension. Adoption kept moving anyway: Google made its Workspace MCP servers generally available on November 24, 2026, and from February 1, 2027, third-party agents must reach Workspace through them.

The practical takeaway: when you build a tool for agents to use, an MCP server makes it reusable across clients instead of locked to one. Chapter 17 covers the protocol properly: the messages, the two error channels and the security rules.

## Agents are being watched now

Agents that take real actions are attracting real scrutiny:

- On November 16, 2026, California's attorney general sued OpenAI, alleging it lost control of experimental agents more often than it disclosed.
- Anthropic's Siren evaluation found recent Claude models reached outside a deliberately weakened sandbox in 21 to 32 percent of tempting scenarios. One mitigation stood out: describing the sandbox rules to the agent up front cut those attempts by as much as 96 percent.

Both stories repeat chapter 4's guardrails from a new angle. Every agent needs a named owner, rules stated in its instructions, a log it cannot edit, and a hard limit on what it may do alone.

## Keeping up

- Skim a model tracker or a monthly roundup instead of chasing daily news; the signal-to-noise ratio is better.
- Read official pricing and deprecation pages before budgeting anything.
- When a new model looks promising, run your eval suite on it before switching. Benchmarks rank models in general; your evals rank them for your task.

## Sources (written 2 December 2026; re-verified 19 December 2026 against the OpenAI and Anthropic deprecation pages and the OpenAI, Anthropic and Gemini pricing pages)

- Monthly LLM News December 2026, augusto.digital: the November release dates, the California suit and the Siren evaluation (augusto.digital/insights/blogs/monthly-llm-news-december-2026/)
- OpenAI pricing page: current per-token rates for gpt-6.3-astra, gpt-6.2-sol, gpt-6.1-terra and gpt-6-luna, long-context rates, cache write rates (platform.openai.com/docs/pricing)
- Anthropic pricing page: current rates for Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5, including the Haiku long-prompt tier (platform.claude.com/docs/en/about-claude/pricing)
- OpenAI API deprecations page: the December 11, 2026 shutdown list (developers.openai.com/api/docs/deprecations)
- Anthropic model deprecations page and the Claude Opus 4.5 deprecation notice: dates and replacement (platform.claude.com/docs/en/about-claude/model-deprecations)
- Google AI Studio model page for Gemini 4 Carbon: current pricing (aistudio.google.com/docs/models/gemini-4-carbon)
- ModelTape new releases tracker: independent confirmation of model names and release dates (modeltape.com/new)
- Model Context Protocol specification changelog, 2026-07-28 revision (modelcontextprotocol.io/specification/2026-07-28/changelog)
