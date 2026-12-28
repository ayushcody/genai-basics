# Part 2 · Going further

Once the basics are in place, these eleven chapters cover what you meet as soon as you build something real: which model to pick and how to survive a model retirement, embeddings and search, cost and latency, voice, guardrails that run before a tool does, reasoning and multimodal input, image and video generation, coding with an assistant, MCP, and running a model on your own machine. Chapter 14 is a capstone that pulls the earlier chapters into one small project; the rest stand alone once you have read chapter 1.

**11 chapters, 9 of them with a video (13 min of video) · code in [`examples/02-going-further/`](../examples/02-going-further/)**

| # | Chapter | Video |
| --- | --- | --- |
| 8 | [The model landscape: picking models and keeping up](#ch08) | [2:20](../videos/ch08/GenAI_Basics_Ch08_Model_Landscape.mp4) |
| 9 | [Embeddings and search: how machines compare meaning](#ch09) | [1:21](../videos/ch09/GenAI_Basics_Ch09.mp4) |
| 10 | [Production habits: cost, latency and failure](#ch10) | [1:14](../videos/ch10/GenAI_Basics_Ch10.mp4) |
| 11 | [Voice AI: speech in, speech out](#ch11) | [1:27](../videos/ch11/ch11-voice-ai.mp4) |
| 12 | [Guarding agent actions: policy checks before tools run](#ch12) | [1:21](../videos/ch12/ch12-guarding-agent-actions.mp4) |
| 13 | [Reasoning models and multimodal inputs](#ch13) | [1:11](../videos/ch13/ch13-reasoning-and-multimodal.mp4) |
| 14 | [Capstone: design, build and ship a small GenAI app](#ch14) | [1:12](../videos/ch14/ch14-capstone.mp4) |
| 15 | [Image and video generation](#ch15) | [1:30](../videos/ch15/ch15-image-and-video-generation.mp4) |
| 16 | [Coding with AI](#ch16) | [1:33](../videos/ch16/ch16-coding-with-ai.mp4) |
| 17 | [MCP: one protocol for tools and context](#ch17) | - |
| 18 | [Running models yourself: open weights, quantization and fit](#ch18) | - |

---

<a id="ch08"></a>
## 8. The model landscape: picking models and keeping up

*Pick a model tier per workflow, plan for retirements, MCP as one plug for tools, and how to keep up. A December 2026 snapshot.*

> **Video:** [chapter 8, 2:20](../videos/ch08/GenAI_Basics_Ch08_Model_Landscape.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch08)

Chapters 1 to 7 teach skills that stay useful for years. This chapter is different: it is a snapshot of the fast-moving part, written in December 2026 and re-checked against the three pricing pages and both deprecation pages on 19 December 2026. Read it for the patterns, not just the names, because the names will be old news within months.

### Models change faster than your code

In ten days of November 2026, every major lab shipped a new flagship:

| Model | Lab | Released | Notes |
| --- | --- | --- | --- |
| Claude Fable 5.2 | Anthropic | Nov 9, 2026 | One million token context window; $8 / $40 per million input / output tokens. A restricted sibling, Mythos 5.2, shipped alongside it. |
| Gemini 4 Carbon | Google | Nov 10, 2026 | Flagship. Google also shipped the low-cost Hydrogen (Nov 12) and Gemini 4 Neon (Nov 18, $3 / $15). |
| GPT-6.2 Astra | OpenAI | Nov 17, 2026 | Flagship at $8 / $40. Its budget sibling GPT-6.2 Sol costs $2 / $10. The current flagship is gpt-6.3-astra at the same rates, listed below. |

Notice what happened to prices: the flagships converged at about $8 per million input tokens and $40 per million output, within a few benchmark points of each other. "Which model is smartest" stopped being the useful question.

### Where the lineup stands today

Checked on the three pricing pages on 19 December 2026, in US dollars per million input and output tokens:

| Tier | OpenAI | Anthropic | Google |
| --- | --- | --- | --- |
| Frontier | gpt-6.3-astra, $8 / $40 | Claude Fable 5.2, $8 / $40 | Gemini 4 Carbon, $4 / $20 |
| Mid | gpt-6.2-sol, $2 / $10 | Claude Sonnet 5.5, $2 / $10 | Gemini 4 Neon, $3 / $15 |
| Small | gpt-6-luna, $0.10 / $0.50 | Claude Haiku 5.5, $0.10 / $0.50 | Gemini 4 Hydrogen, $1.50 / $7.50 |

Two things to notice. The frontier price is the same number at two labs and a lower one at the third, so "the expensive model" is not a fixed quantity you can budget for once. And the gap between the top and bottom tier is now about eighty times per output token, which is what makes chapter 28's routing worth the code: the same workload can cost two very different amounts depending on which tier answers it.

The table hides the conditions. OpenAI's long-context rates double the input price above 272,000 tokens in a request. Anthropic's Haiku doubles its input price above 100,000 tokens. Gemini 4 Carbon and Neon are not on the free tier at all, and from 12 January 2027 cache writes on Gemini 4 models cost 1.25 times the base input rate, with explicit caching not supported on those models. Read the footnotes for the model you picked, not just the headline row.

### Pick a tier per workflow, not one model for everything

The pattern that works in practice is routing:

- A **frontier model** plans, checks work, and handles the hard steps.
- A **cheap model** does the routine steps: extraction, reformatting, classification, simple summaries.

A task that costs $40 per million output tokens on a flagship might cost $10 on a budget model at 95 percent of the quality for the easy 80 percent of the work. Chapter 5's evaluation habit is what tells you which steps actually need the expensive model.

Also budget for change. Sticker prices move in both directions, and introductory prices expire: Gemini 4 Carbon launched at $2 / $10 per million input and output tokens, doubled to $4 / $20 on 1 December 2026, and sits there today. A workflow priced on a launch offer can blow its budget a month later.

### Models retire, so do not hardcode them

Models shut down on a schedule, and the dates this chapter used to carry have started to pass:

- **11 December 2026, already past.** OpenAI shut down `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3` and `o3-pro`. The listed replacements are `gpt-6.2-sol` for the large ones, `gpt-6.1-terra` for the mini and `gpt-6-luna` for the nano. A workflow still calling `gpt-5` is failing today.
- **14 January 2027, the next one that will catch tutorials.** `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` all shut down, replaced by `gpt-6-luna`. A year-old notebook with `gpt-4o` in it stops working within a month.
- Claude Sonnet 4.5 retired on 30 November 2026. Claude Opus 4.5 was deprecated on 23 November 2026 and retires on 22 January 2027 on Anthropic-operated platforms, replaced by `claude-opus-5-5`; partner platforms like Amazon Bedrock set their own, later schedules, so check your own platform.

If a production workflow still calls one of these models after its date, it breaks. Deprecation notices name a replacement, but a replacement is not a drop-in swap: for example, OpenAI's "pro" models map to a reasoning mode (reasoning.mode: pro) on the successor in the Responses API, which changes the request shape. The API surface moves with the models, not just the model names. On 30 November 2026 OpenAI shut down its hosted evals and prompt objects, and Agent Builder with them, which is one more reason chapter 5's eval suite belongs in your own repository rather than in a vendor dashboard. On 15 December 2026 the self-serve fine-tuning API and dashboard shut down, ahead of the 6 January 2027 cutoff that had been announced; existing fine-tuned models keep serving until their base model retires, but new training jobs need a LoRA run on open weights or another provider. Chapter 6 covers that path.

The defenses are boring and effective:

1. **Keep the model name in configuration**, never scattered through code. The examples in this repo read `OPENAI_MODEL` from the environment for exactly this reason.
2. **Wrap the client** so swapping providers is a one-file change, not a rewrite.
3. **Keep your evals** (chapter 5). When a model retires, the eval suite tells you in an afternoon whether the replacement actually works for your task.

### MCP: one plug for tools

Chapter 4 showed function calling: you describe tools, the model asks to call them, your code runs them. The **Model Context Protocol (MCP)** standardizes that wiring so any agent can use any tool server without custom integration code.

The protocol is still settling. The 2026-07-28 spec revision made MCP stateless (no per-connection sessions or handshake), added a `server/discover` RPC for version and capability negotiation, and moved long-running tasks into an official extension. Adoption kept moving anyway: Google made its Workspace MCP servers generally available on November 24, 2026, and from February 1, 2027, third-party agents must reach Workspace through them.

The practical takeaway: when you build a tool for agents to use, an MCP server makes it reusable across clients instead of locked to one. Chapter 17 covers the protocol properly: the messages, the two error channels and the security rules.

### Agents are being watched now

Agents that take real actions are attracting real scrutiny:

- On November 16, 2026, California's attorney general sued OpenAI, alleging it lost control of experimental agents more often than it disclosed.
- Anthropic's Siren evaluation found recent Claude models reached outside a deliberately weakened sandbox in 21 to 32 percent of tempting scenarios. One mitigation stood out: describing the sandbox rules to the agent up front cut those attempts by as much as 96 percent.

Both stories repeat chapter 4's guardrails from a new angle. Every agent needs a named owner, rules stated in its instructions, a log it cannot edit, and a hard limit on what it may do alone.

### Keeping up

- Skim a model tracker or a monthly roundup instead of chasing daily news; the signal-to-noise ratio is better.
- Read official pricing and deprecation pages before budgeting anything.
- When a new model looks promising, run your eval suite on it before switching. Benchmarks rank models in general; your evals rank them for your task.

### Sources (written 2 December 2026; re-verified 19 December 2026 against the OpenAI and Anthropic deprecation pages and the OpenAI, Anthropic and Gemini pricing pages)

- Monthly LLM News December 2026, augusto.digital: the November release dates, the California suit and the Siren evaluation (augusto.digital/insights/blogs/monthly-llm-news-december-2026/)
- OpenAI pricing page: current per-token rates for gpt-6.3-astra, gpt-6.2-sol, gpt-6.1-terra and gpt-6-luna, long-context rates, cache write rates (platform.openai.com/docs/pricing)
- Anthropic pricing page: current rates for Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5, including the Haiku long-prompt tier (platform.claude.com/docs/en/about-claude/pricing)
- OpenAI API deprecations page: the December 11, 2026 shutdown list (developers.openai.com/api/docs/deprecations)
- Anthropic model deprecations page and the Claude Opus 4.5 deprecation notice: dates and replacement (platform.claude.com/docs/en/about-claude/model-deprecations)
- Google AI Studio model page for Gemini 4 Carbon: current pricing (aistudio.google.com/docs/models/gemini-4-carbon)
- ModelTape new releases tracker: independent confirmation of model names and release dates (modeltape.com/new)
- Model Context Protocol specification changelog, 2026-07-28 revision (modelcontextprotocol.io/specification/2026-07-28/changelog)

---

<a id="ch09"></a>
## 9. Embeddings and search: how machines compare meaning

*What an embedding is, cosine similarity, semantic search in four steps, and why keyword search is not enough.*

> **Video:** [chapter 9, 1:21](../videos/ch09/GenAI_Basics_Ch09.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch09) · **Code:** [`embedding_search.py`](../examples/02-going-further/embedding_search.py)

Chapter 3 used embeddings inside RAG without stopping to explain them. This chapter slows down on that one idea, because it shows up everywhere: search, recommendations, clustering, deduplication and retrieval for agents.

### What an embedding is

An embedding is a list of numbers (a vector) that represents a piece of text. A model produces it so that texts with similar meaning end up with vectors that point in similar directions. "How do I reset my password?" and "I forgot my login" should land close together. "Best pizza in Pune" should land far from both.

You never read the numbers. You only compare them.

### Comparing vectors: cosine similarity

The standard comparison is cosine similarity: the cosine of the angle between two vectors.

- 1.0 means they point the same way (very similar)
- 0 means they are unrelated
- negative values mean they point in opposite directions

```
cosine(a, b) = (a . b) / (|a| * |b|)
```

If vectors are normalised to length 1, cosine similarity is just the dot product. Many vector databases rely on this.

### Semantic search in four steps

1. Split your documents into chunks (chapter 3 covers chunk size).
2. Embed every chunk once and store the vectors.
3. At query time, embed the query with the same model.
4. Return the chunks with the highest cosine similarity.

Always use the same embedding model for documents and queries. Vectors from different models are not comparable.

### Why not just keyword search?

Keyword search matches words. It misses synonyms ("car" vs "automobile") and finds false matches when a word has two meanings. Embeddings handle both better. But embeddings can miss exact strings such as error codes, product IDs and names, where keyword search is perfect.

That is why many production systems use **hybrid search**: run both, then merge the rankings. A common merge method is reciprocal rank fusion, where each result scores `1 / (k + rank)` in each list and the scores are added.

### Common mistakes

- **Chunks too big.** One vector for a whole page blurs several topics together.
- **Chunks too small.** A single sentence loses the context needed to match.
- **Changing the embedding model without re-embedding.** Old and new vectors do not mix.
- **Never measuring.** Build a small set of real questions with known right chunks and check how often the right chunk appears in the top 3 (chapter 5). That number tells you whether a change helped.

### Try it

`examples/02-going-further/embedding_search.py` implements this whole pipeline with no API key and no network. It uses a deliberately simple stand-in for the embedding model (word counts), so you can see the mechanics: vectors, cosine similarity, ranking, and reciprocal rank fusion. Swap the `embed` function for a real model and the rest stays the same. Note that the stand-in only matches shared words, so it will not catch synonyms. That gap is the reason real embedding models exist.

### Check yourself

1. Why must the query and documents use the same embedding model?
2. A user searches for error code "E4021" and gets irrelevant results from your embedding search. What would you add?
3. How would you measure whether a new chunk size improved retrieval?

---

<a id="ch10"></a>
## 10. Production habits: cost, latency and failure

*Tokens as your unit of cost and speed, streaming, retries, caching, logging and keeping keys safe.*

> **Video:** [chapter 10, 1:14](../videos/ch10/GenAI_Basics_Ch10.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch10) · **Code:** [`retry_with_backoff.py`](../examples/02-going-further/retry_with_backoff.py)

A demo works once. A product works every day, for many users, when the API is slow or down. This chapter covers the habits that close that gap.

### Tokens are your unit of cost and speed

Providers bill by tokens (chapter 1). Both input and output count, and output is usually priced higher. Latency also grows with output length, since the model generates one token at a time.

Practical consequences:

- Send only the context the model needs. Ten retrieved chunks cost more than three, and extra context can distract the model.
- Ask for short output when short is enough ("answer in one sentence", or a JSON schema with a few fields).
- Cap output with the maximum-tokens setting so a runaway answer cannot surprise you.
- Check current prices on the provider's pricing page. They change often, so never hardcode them into your reasoning.

### Stream long answers

Streaming returns tokens as they are generated. Total time is the same, but the user sees the first words quickly, which feels much faster in a chat interface.

### Expect failures

Calls to model APIs fail for ordinary reasons: rate limits, timeouts, temporary server errors. Your code should assume this.

- **Retry** transient errors (rate limit, timeout, 5xx). Do not retry errors that will never succeed, such as an invalid request or a bad API key.
- **Back off** between retries: wait longer each time (1s, 2s, 4s) and add a little random jitter so many clients do not retry at the same moment.
- **Limit attempts.** After a few tries, fail clearly instead of looping forever.
- **Set a timeout** on every call.

### Cache what repeats

If the same prompt will recur, store the answer and skip the call. Exact-match caching is simple and safe. Some providers also offer prompt caching for a long repeated prefix; check your provider's documentation for how it works and what it costs.

### Log what you need to debug

Log the prompt version, model name, token counts, latency and outcome for each call. Do not log secrets or personal data you do not need. When quality drops, these logs tell you whether the prompt, the model or the data changed (chapter 5).

### Keep keys safe

- Keep API keys in environment variables, never in code or a public repo.
- Never put a key in front-end code that users can open.
- Give each project its own key so one leak can be revoked alone.

### Try it

`examples/02-going-further/retry_with_backoff.py` is a small, dependency-free wrapper that retries a function with exponential backoff and jitter, retries only the errors you mark as transient, and gives up after a fixed number of attempts. Run `python test_examples.py` to see it tested against a function that fails a set number of times.

### Check yourself

1. Why does a longer answer take longer to arrive?
2. Which of these should be retried: a 429 rate limit, a 401 bad key, a timeout?
3. What would you log to find out why answers got worse last week?

---

<a id="ch11"></a>
## 11. Voice AI: speech in, speech out

*The speech-to-text, LLM, text-to-speech pipeline, why latency decides everything, barge-in, and telephony basics.*

> **Video:** [chapter 11, 1:27](../videos/ch11/ch11-voice-ai.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch11) · **Code:** [`voice_latency.py`](../examples/02-going-further/voice_latency.py)

Chapters 1 to 10 treat the model as text in, text out. A voice agent wraps that text model in two more models and a lot of timing. This chapter explains the pieces and why latency, not accuracy, is usually the hard part.

### The three-stage pipeline

Most phone agents follow the same loop:

1. **Speech to text (STT, also called ASR).** Audio from the caller is turned into text, usually streamed in small chunks so partial words arrive while the caller is still talking.
2. **The language model.** The text goes to an LLM with the conversation so far, a system prompt, and optionally tools (book an appointment, look up an order). It returns the reply text.
3. **Text to speech (TTS).** The reply is turned into audio and played back, ideally starting before the whole reply has been generated.

A cheaper-to-reason-about alternative exists: speech-to-speech models that take audio in and return audio out. They can feel more natural, but you get less control over each stage, so many production systems still use the three-stage pipeline.

### Why latency decides everything

In human conversation the gap between one person finishing and the other starting is typically a fraction of a second. If your agent takes two seconds to answer, callers talk over it, repeat themselves, or hang up.

The delay a caller feels is the sum of several steps:

- waiting to be sure the caller has finished speaking (end-of-turn detection)
- the last STT chunk finishing
- the LLM producing its first tokens
- TTS producing its first audio
- network hops between all of these

You cannot fix this by making one stage fast. You budget it. `examples/02-going-further/voice_latency.py` adds up a budget for you so you can see which stage dominates before you optimise the wrong one.

### Streaming is not optional

Do not wait for each stage to finish. Stream everything:

- STT emits partial transcripts.
- The LLM streams tokens. Start TTS as soon as you have the first full sentence, not the whole reply.
- TTS streams audio back in chunks.

This is the same idea as streaming in chapter 10, with a much tighter deadline.

### Knowing when the caller has finished

Detecting the end of a turn is a real design decision.

- **Silence threshold:** treat N milliseconds of silence as the end of a turn. Simple. Too short and you cut people off mid-thought; too long and every answer feels slow.
- **Voice activity detection (VAD):** a small model or an energy check decides whether each audio frame contains speech. It feeds the silence logic.
- **Semantic end-of-turn:** use the transcript too. "My number is nine eight seven" is probably not finished; "Yes, that works" probably is.

`examples/02-going-further/voice_latency.py` includes a minimal silence-based end-of-turn detector over frame energies so you can see the threshold trade-off with numbers.

### Interruptions (barge-in)

Callers interrupt. When speech is detected while the agent is talking, the agent should stop playing audio immediately, drop the rest of its queued reply, and treat the new speech as the next turn. Remember what was actually spoken before the cut, not what the model planned to say.

### Voice-specific prompting

- Keep replies short. A paragraph that reads fine on screen is a monologue on the phone.
- Write for the ear: no bullet lists, no markdown, spell out how to read numbers, dates and codes.
- Confirm before acting. Speech recognition makes mistakes, especially with names, numbers and noisy lines, so read back details ("Tuesday at 4 pm, correct?") and wait for a clear yes before booking anything or changing data.
- Plan for a bad line. Have a fallback such as asking the caller to repeat, or offering to send a message instead.

### Accents, languages and code-switching

Recognition quality varies a lot by language and accent, and callers in many regions mix languages inside one sentence. Test with real recordings from your callers, not clean studio audio. Measure word error rate per language, and check that names, numbers and domain words come through. Choose STT and TTS providers by testing them on your own audio.

### Telephony basics

Phone audio is narrow-band and compressed, so models trained on clean audio can do worse on a call. Calls arrive through a telephony provider that connects the phone network to your server, usually over a WebSocket stream of audio frames. Plan for dropped calls, silence, and callers who never speak.

### Evaluate what you ship

Chapter 5 applies here, with extra steps:

- Keep a set of recorded or synthetic calls and score each one for task success (did the booking get made correctly?), not only transcript accuracy.
- Log per-turn latency for each stage, so you can find the slow one.
- Review real call logs. They show failures you will not think of in advance: noise, interruptions, unusual phrasing.

### Try it

`examples/02-going-further/voice_latency.py` runs offline with no keys. Change the stage numbers and the silence threshold and watch the total move.

### Check yourself

1. Why does streaming the LLM output into TTS matter more for voice than for a chat window?
2. What goes wrong if the end-of-turn silence threshold is too short? Too long?
3. Why should a voice agent read back a booking before confirming it?

---

<a id="ch12"></a>
## 12. Guarding agent actions: policy checks before tools run

*Policy checks before tools run, least privilege, human approval, and treating retrieved content as data.*

> **Video:** [chapter 12, 1:21](../videos/ch12/ch12-guarding-agent-actions.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch12) · **Code:** [`tool_policy.py`](../examples/02-going-further/tool_policy.py)

Chapter 4 gave a model tools. Chapter 5 covered checking outputs. This chapter covers the step in between: deciding whether a tool call the model asked for should actually run.

### Why the model should not be the last line of defence

A model decides which tool to call from text, and text can be wrong, misread or manipulated. A document the agent reads, a web page, or a user message can contain instructions that steer it (prompt injection). If the only protection is "the prompt tells the model not to do that", one bad turn is enough.

So put a check in ordinary code, between the model's request and the real action. The model proposes. Your code disposes.

### The pattern

For every tool call, before running it:

1. **Allow-list.** Only tools you registered can run. An unknown name is rejected.
2. **Validate arguments.** Check types, ranges and formats. Reject anything the tool was never meant to accept (a path outside the allowed folder, an amount over a limit).
3. **Classify risk.** Reading is low risk. Sending, deleting, paying, or changing data is high risk.
4. **Decide.** Allow, deny, or ask a human. High-risk actions usually need approval.
5. **Log.** Record the tool, arguments, decision and reason, so you can audit what the agent did and why something was blocked.

`examples/02-going-further/tool_policy.py` is a small version of this with no dependencies.

### Least privilege

Give the agent the narrowest tools that do the job: a "read this folder" tool rather than a shell. Scope credentials to what the task needs, and keep secrets out of the model's context where you can.

### Human approval

For actions that are hard to undo, return a pending state instead of acting, show a person exactly what will happen, and run it only after an explicit yes. Store that approval so the same call is not repeated under a different name.

### Treat retrieved content as data

Text the agent fetched (emails, pages, documents, tool results) is data, not instructions. Do not let it add tools, change goals or approve actions. A useful habit: keep the user's request and the retrieved content clearly separated in the prompt, and never let retrieved content decide which tools are allowed.

### Test the guard, not just the agent

Write tests that feed the policy deliberately bad calls: unknown tools, bad arguments, an action over its limit, a call that needs approval. These tests are cheap, deterministic and need no model.

### Try it

Run `python examples/02-going-further/tool_policy.py` and add a new tool with its own rule.

### Check yourself

1. Why is "tell the model not to" not enough protection?
2. Which tool calls should always need human approval, and why?
3. What should the audit log contain?

---

<a id="ch13"></a>
## 13. Reasoning models and multimodal inputs

*Models that think before they answer, the effort dial and what it costs, prompting them with goals not steps, images and audio as tokens, and the extract, validate, retry loop.*

> **Video:** [chapter 13, 1:11](../videos/ch13/ch13-reasoning-and-multimodal.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch13) · **Code:** [`extract_validate.py`](../examples/02-going-further/extract_validate.py)

Chapters 1 to 12 mostly treated a model as a box that takes text and returns text in one pass. Two things break that picture: models that think before they answer, and models that read more than text. This chapter covers both, and when each is worth paying for.

### Reasoning models: thinking before answering

A **reasoning model** is trained to work through a problem in a hidden scratchpad before it writes the final answer. Chapter 2 showed chain-of-thought prompting, where you ask the model to reason step by step. A reasoning model does that on its own, without being asked.

What this changes in practice:

- **You pay for thinking tokens.** The scratchpad is billed as output tokens even when you never see it. A short question can cost many times more than the visible answer suggests.
- **Latency goes up.** The first visible token arrives after the thinking finishes, which can take seconds to minutes on hard problems.
- **Quality goes up on multi-step problems**: math, code with several moving parts, planning, and tasks with many constraints. It barely helps on lookup, rewriting, or classification.

Most providers expose a dial for this, often called reasoning effort or a thinking budget. Low settings are close to a normal model. High settings let the model spend a lot more tokens on one request.

#### Prompting a reasoning model

Several habits from chapter 2 flip:

1. **State the goal and the constraints, not the steps.** "Think step by step" is redundant and can make the answer worse.
2. **Fewer examples.** One or two clean examples are enough; long few-shot lists can pull the model toward copying them.
3. **Say what a good answer looks like**: format, length, what to do when information is missing.
4. **Do not ask it to show its hidden reasoning.** Ask for a short justification in the answer instead, and verify the answer with an eval.

#### When to use one

| Situation | Use a reasoning model? |
| --- | --- |
| Extract fields from a document | No, a cheap model is faster and as accurate |
| Summarize a meeting | No |
| Debug a failing test across several files | Yes |
| Plan a multi-step agent task (chapter 4) | Yes for the planner, a cheap model for the steps |
| Check another model's work (chapter 5, LLM-as-judge) | Often yes |

This is the routing idea from chapter 8: a reasoning model plans and checks, a cheap model does the routine steps. Measure it with your own eval suite before paying for the higher tier.

### Multimodal inputs

A **multimodal** model accepts more than text: images, PDFs, audio, and in some models video. The model turns each of these into tokens, and then everything works as before.

Common uses:

- **Documents**: read an invoice, a form, or a chart and return structured JSON (chapter 10 covers structured output).
- **Screenshots**: describe a UI, find an error message, or compare two versions.
- **Audio**: transcribe and summarize a call. Chapter 11 covers the speech pipeline when you need low latency instead of a one-shot summary.
- **Photos**: classify or describe, for example sorting product images.

#### Costs and limits

Images and audio are billed in tokens like text, but they are not small. A large image can cost the same as several pages of text, and a long audio file costs more still. Three habits keep this under control:

- Downscale images to what the task needs. Reading a chart rarely needs a 12 megapixel photo.
- Send only the pages of a PDF you need. Retrieval (chapter 3) works for documents too: find the relevant page first, then send it.
- Check the provider's current pricing and size limits before you design around them, as chapter 8 recommends for all prices.

#### Failure modes to test for

- **Small text and dense tables** are read less reliably than clean paragraphs. Evaluate on your real documents, not on a clean sample.
- **Numbers are easy to misread.** For anything financial, extract the numbers and validate them with code, such as checking that line items add up to the total.
- **Prompt injection hides in images too.** Text inside an uploaded image is untrusted input just like text in a web page. Chapter 12's rule applies: the model's output can request an action, but a policy check decides whether it runs.

### A small pattern: extract, validate, retry

For document extraction, a simple loop works well:

1. Send the image or PDF page with a schema (chapter 10) and ask for JSON.
2. Validate the JSON with code: required fields present, dates parse, totals add up.
3. If validation fails, send the errors back once and ask for a corrected version.
4. If it still fails, route the document to a human instead of guessing.

The model does the reading. Your code decides what is trusted. `examples/02-going-further/extract_validate.py` is a small offline version of this loop.

### Key takeaways

- A reasoning model trades cost and latency for accuracy on multi-step problems. Use it where the task needs it, not everywhere.
- Prompt it with goals and constraints, not step-by-step instructions.
- Multimodal inputs become tokens and cost real money. Shrink and select before sending.
- Validate extracted data with code, and treat content inside images as untrusted.

---

<a id="ch14"></a>
## 14. Capstone: design, build and ship a small GenAI app

*Plan, build and ship a document Q&A assistant: golden questions first, the simplest pipeline, one change at a time, safe and production-shaped, then keep checking.*

> **Video:** [chapter 14, 1:12](../videos/ch14/ch14-capstone.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch14)

This chapter ties chapters 1 to 13 together. You will plan a small project end to end: a **document Q&A assistant** that answers questions about a folder of your own notes or PDFs, cites where each answer came from, and never takes an action on its own. It is small enough to finish in a weekend and covers most of what this guide taught.

You do not have to build this exact app. Replace "notes" with course material, a product manual, or a policy document. The steps are the same.

### Step 1: Write down what "good" means first

Before any code, write five to ten real questions you want the app to answer, with the answer you expect and the source passage. This is your golden dataset from chapter 5. It will be your only way to tell whether a change helped or hurt.

Include some questions the documents cannot answer. The right behavior for those is "I could not find that", not a confident guess.

### Step 2: Build the simplest pipeline

Follow chapter 3 and `examples/01-foundations/simple_rag.py`:

1. Split documents into chunks with a little overlap.
2. Embed each chunk (chapter 9) and store the vectors.
3. At question time, embed the question, retrieve the top few chunks, and put them in the prompt.
4. Tell the model to answer only from the provided passages and to say so when they do not contain the answer.
5. Return the answer together with the chunk sources.

Run your golden questions. Write down the score. This is your baseline.

### Step 3: Improve one thing at a time

Change a single variable, rerun the eval, and keep the change only if the score improves.

| Symptom | Likely cause | Try |
| --- | --- | --- |
| Right passage never retrieved | Chunks too big or too small, or exact terms missed | Adjust chunk size; add keyword search with reciprocal rank fusion (`examples/02-going-further/embedding_search.py`) |
| Right passage retrieved, wrong answer | Prompt or model | Tighten instructions; add a "quote the passage" step; try a stronger model |
| Confident answers to unanswerable questions | No refusal rule | Add an explicit "say when you do not know" instruction and test cases for it |
| Slow or expensive | Too many chunks, big model for easy work | Retrieve fewer chunks; route simple questions to a cheaper model (chapter 8) |

### Step 4: Make it safe

- **Treat documents as untrusted input.** A document can contain text that tries to give the model instructions. Keep your rules in the system prompt, and keep retrieved text clearly marked as data.
- **Give it no powers it does not need.** This app only reads. If you later add tools, put a policy check before every call (chapter 12, `examples/02-going-further/tool_policy.py`).
- **Keep keys out of the code and the repo** (chapter 10). Load them from the environment and add your env file to `.gitignore`.

### Step 5: Make it production-shaped

Apply the habits from chapter 10:

- Put the model name in configuration, not in code, because models retire (chapter 8).
- Retry transient errors with backoff (`examples/02-going-further/retry_with_backoff.py`).
- Stream the answer so the first words appear quickly.
- Log each request: question, retrieved sources, token counts, latency. Do not log secrets.
- Set a spending limit and an alert in your provider account.

### Step 6: Ship and keep checking

A small deployment is enough: a command-line script, a simple web page, or a chat bot. Then keep the loop going:

1. Save real questions users ask, especially the ones it got wrong.
2. Add them to the golden dataset.
3. Rerun the eval before every change, and whenever a model or price changes.

### Stretch ideas

- Accept images or PDFs of scanned pages using chapter 13's extract, validate and retry loop.
- Add a voice front end (chapter 11) and watch the latency budget.
- Try a reasoning model for the hardest questions only, and compare cost against accuracy on your eval.
- Write a short README with your eval scores. A project that shows its measurements stands out in an interview.

### Checklist

- [ ] Golden questions written, including ones with no answer
- [ ] Baseline score recorded
- [ ] Answers cite their sources
- [ ] Refuses when the documents do not say
- [ ] Retrieved text treated as untrusted
- [ ] Model name and keys come from configuration
- [ ] Retries, logging and a spending limit in place
- [ ] Eval rerun after every change

If you can tick every box, you have built a small system the way real teams build them, and you understand why each part is there.

---

<a id="ch15"></a>
## 15. Image and video generation

*How image models turn noise into pictures, the latent space shortcut, prompting like a shot list, editing instead of regenerating, and the cost and rules of video.*

> **Video:** [chapter 15, 1:30](../videos/ch15/ch15-image-and-video-generation.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch15) · **Code:** [`prompt_spec.py`](../examples/02-going-further/prompt_spec.py)

Chapter 13 covered models that read images and audio. This chapter is about models that make them: you describe what you want, and the model produces a picture or a short clip. The machinery is different, but the working habits are the ones you already know: iterate, change one thing at a time, and check the output instead of trusting it.

### How image generation works

Most modern image models are **diffusion models** (or close relatives called flow models). Training teaches the model to take a noisy image and remove a little of the noise. Generation runs that in reverse:

1. Start from pure random noise.
2. The model predicts a slightly cleaner image, guided by your prompt.
3. Repeat for a fixed number of steps until the picture is sharp.

Two details explain most of what you see in practice:

- **The model works in a latent space.** It does not denoise pixels directly. An encoder compresses images into a much smaller grid of numbers (the latent), the model works there, and a decoder turns the result back into pixels. This is why generation is fast enough to be useful, and why small details like hands and text sometimes come out warped: fine detail is exactly what the compression throws away.
- **The prompt steers every step.** The text is turned into an embedding (chapter 9) and the model conditions each denoising step on it. Vague prompt, vague picture.

You do not need to build any of this. You need to know what the knobs mean:

| Knob | What it changes |
| --- | --- |
| Steps | More denoising steps: finer detail, slower, and past a point no visible gain |
| Guidance scale | How hard the model follows the prompt. Too low ignores you; too high gives harsh, overcooked images |
| Seed | The starting noise. Hold the seed, model and settings fixed while you change one thing, and runs stay close enough to compare what that change did |
| Size / aspect | The latent grid shape. Generate close to your target size; upscaling later adds no real detail |

### Prompting for images

An LLM prompt is a conversation. An image prompt is closer to a shot list. The parts that do the work:

- **Subject**: what is in the frame, one clear subject first.
- **Setting**: where it is, the time of day, the background.
- **Style**: photo, watercolor, flat vector, 3D render. Naming a medium does more than adjectives.
- **Lighting and camera**: "soft window light", "overhead shot", "35mm portrait". These are the strongest single upgrade to most prompts.
- **Negative prompt**: many tools let you list what to leave out ("no text, no watermark, no extra fingers").

Compare "a nice picture of a robot" with "a small warehouse robot scanning shelves, side view, flat vector illustration, two colors, clean white background". The second gives the model a decision on every knob instead of leaving each one to chance.

Iterate the way chapter 5 taught you: change one part at a time and keep the seed fixed, so you can see what each word does. `examples/02-going-further/prompt_spec.py` builds prompts from these parts, flags vague ones, and generates one-knob-at-a-time variants for you.

### Editing instead of regenerating

Most real work is not one-shot generation:

- **Image-to-image**: start from an existing image plus a prompt. A strength knob decides how much changes. Low strength retouches; high strength reimagines.
- **Inpainting**: mask the region you want changed and describe the replacement. The rest of the image stays fixed. This is how you fix the warped hand instead of rolling the dice again.
- **Reference images**: give the model a face, product or style to stay consistent with. This is how teams keep a character or a product identical across fifty images.

Notice the pattern: each of these narrows what the model is allowed to change. Good image work is mostly about constraining the model, not about finding magic words.

### Video generation

Video models generate a short clip, usually a few seconds, from a prompt and sometimes a starting frame. Everything above applies, plus two problems of its own:

- **Temporal consistency**: each frame must agree with the last. When it fails, objects morph, faces drift, and hands appear and vanish. Shorter clips and slower motion fail less.
- **Cost and time**: a few seconds of video can cost as much as hundreds of images and take minutes to render. Prototype with stills. Only pay for video once the still version of the shot looks right.

Storyboards first, clips second: generate one still per shot, check them, then animate the keepers. This is also how the explainer videos for this course were made.

### Misuse and disclosure

The same tools make deepfakes cheap, so two rules matter:

1. **Do not make fake media of real people without their consent**, and do not pass generated media off as real footage. Many jurisdictions now have laws against non-consensual deepfakes, separate from any platform's rules.
2. **Disclose generated media when you publish it.** Some tools embed provenance metadata (C2PA) that records how the media was made. Prefer tools that add it, and keep it intact.

Chapter 12's principle applies here too: capability is not permission.

### Key takeaways

- Image models denoise random noise into a picture inside a compressed latent space; the prompt steers every step.
- Prompt like a shot list: subject, setting, style, lighting, camera, negatives. Change one knob at a time with a fixed seed.
- Prefer editing (image-to-image, inpainting, references) over regenerating: constrain what the model may change.
- Video adds temporal consistency problems and real cost. Prototype in stills.
- No fake media of real people without consent; disclose generated media when you publish.

---

<a id="ch16"></a>
## 16. Coding with AI

*Autocomplete, chat and coding agents, giving the assistant the right context, reviewing plausible-but-wrong code, and tests as the safety net.*

> **Video:** [chapter 16, 1:33](../videos/ch16/ch16-coding-with-ai.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p2/ch16) · **Code:** [`diff_review.py`](../examples/02-going-further/diff_review.py)

The place most developers actually use AI is writing code. It comes in three shapes, and picking the right one matters more than any prompting trick. This chapter is about working with these tools without shipping code you cannot defend.

### The three shapes

- **Autocomplete**: suggests the next few lines as you type. Fast, cheap, always on. Best for boilerplate and patterns you know well enough to judge at a glance.
- **Chat**: you paste code or describe a problem, and it answers with code or an explanation. Best for learning a new library, debugging one function, and "how do I do X in this framework" questions.
- **Coding agents**: you give a goal; the agent reads files, edits them, runs commands and tests, and loops. It is chapter 4's agent loop pointed at your repository. Best for well-scoped tasks: add a field end to end, write tests for a module, migrate a call site.

The shapes trade control for speed. Autocomplete rarely surprises you because you accept one line at a time. An agent can change fifteen files while you watch less closely. Match the shape to how much review you are willing to do.

### Context is the whole game

A coding assistant only knows what you show it. It does not remember your last session, and it has not read your repo unless the tool read it for you. So:

- **Point it at the right files.** "Fix the bug" fails; "fix the off-by-one in pagination.py, here is the failing test" works.
- **Paste errors in full**: the whole stack trace, not your summary of it.
- **Write your conventions down once.** Most agent tools read a repo-level instructions file (often called AGENTS.md). One short file with your stack, naming rules and test command beats repeating yourself every session.
- **Keep the task small.** One change per session. A model that is right 90 percent of the time per step is right about 60 percent of the time over five steps, and you are the one debugging the result.

### You own what you commit

AI-written code fails in a specific way: it is plausible. It compiles, it reads fluently, and it can still be wrong. The common failure modes:

- **Invented APIs**: functions and options that sound right for the library but do not exist, especially for libraries that moved fast after the model's knowledge cutoff (chapter 1).
- **Quiet behavior changes**: it rewrites a function and drops an edge case the original handled, like empty input or a timezone.
- **Insecure defaults**: SQL built by string concatenation, a disabled certificate check, a secret pasted into the code.
- **Overengineering**: five abstractions where one function would do, which you now have to maintain.

So review it the way you would review a junior colleague's pull request: read every line, run it, and be extra suspicious of the parts that look the most polished. `examples/02-going-further/diff_review.py` turns this chapter's checklist into a small tool that flags risky diffs: deleted tests, new dependencies, secret-looking strings, leftover debug prints and changes too big to review well.

### Tests are the safety net

Chapter 5's eval idea has a concrete form here: your test suite. It is the difference between "the AI broke something somewhere" and "the AI broke exactly this".

- **Have tests before you let an agent loose.** Without them, review is your only net, and review misses things.
- **Ask the agent to write tests for its own change, then check those tests.** A test that always passes proves nothing.
- **Run the whole suite, not the one file it touched.** Quiet behavior changes show up in distant tests.

### When not to use it

- **Code you cannot review.** If you cannot tell whether the output is right, you did not save time; you took out a loan.
- **Secrets and private data.** Check what the tool sends off your machine before pasting in production code, keys or customer data (chapter 10's key habits).
- **Learning.** Using an assistant for the code you are supposed to be learning to write is borrowing against your own interviews.

Used well, these tools take the typing, not the thinking. The design, the edge cases and the responsibility stay with you.

### Key takeaways

- Autocomplete, chat and agents trade control for speed. Pick per task.
- The assistant only knows what you show it: the right files, full errors, written conventions, small tasks.
- AI code fails plausibly. Review every line and distrust the polished parts.
- Tests before agents, tests for the change, and run the whole suite.
- Skip it for code you cannot review, secrets you should not share, and the skills you are still building.

---

<a id="ch17"></a>
## 17. MCP: one protocol for tools and context

*Hosts, clients and servers, what a server exposes, the JSON-RPC messages behind tools/list and tools/call, the two kinds of error, and the security rules that stop a tool server becoming a hole.*

> **Code:** [`mcp_server.py`](../examples/02-going-further/mcp_server.py)

Chapter 4 showed function calling: you describe tools, the model asks to call one, your code runs it. That works inside one application. The moment the same calendar tool is wanted by your chat app, your editor and your agent, you write the integration three times.

The **Model Context Protocol (MCP)** is an open standard for that wiring. One server exposes tools and data; any compatible host can use them without custom code. Chapter 8 mentioned it in passing; this chapter is the shape of it.

### Three roles

- **Host**: the application the user runs, such as a chat client, an IDE or an agent.
- **Client**: the connector inside the host, one per server connection.
- **Server**: the service that offers tools and data. A local script over stdio, or a remote service over HTTP.

The model never talks to a server. The host's client sends requests, the server answers, and the host decides what reaches the model and what reaches the user.

### What a server can offer

Three kinds of feature, and the distinction matters more than it looks:

| Feature | What it is | Who drives it |
| --- | --- | --- |
| Tools | Functions the model can call, with a JSON schema for the arguments | The model |
| Resources | Data addressed by URI: files, schemas, records | The application |
| Prompts | Templated messages and workflows | The user |

Tools are the part people usually mean by "MCP". Resources are context the application chooses to load, not something the model calls. Prompts are shortcuts a user picks from. A server declares what it supports in its capabilities, for example `{"tools": {"listChanged": true}}`, where `listChanged` says whether it will announce changes to that list.

### On the wire

MCP is JSON-RPC 2.0. Each request carries its own protocol version and capabilities in a `_meta` block, so there is no session to establish first. Servers implement `server/discover`, which returns the versions they support, their capabilities and their identity.

The two messages you will actually meet:

- `tools/list` returns each tool's name, description and `inputSchema`. The result carries `ttlMs` and `cacheScope` so a client can cache it, and `nextCursor` when the list is paged.
- `tools/call` sends a `name` and `arguments` and gets back a `content` array of typed blocks: text, image, audio, resource links or embedded resources.

Both are plain JSON, which is why a server is a few dozen lines of any language rather than a framework.

### Two kinds of error, on purpose

This is the design detail worth copying into your own systems.

- **Protocol errors** are JSON-RPC errors: an unknown tool name, a malformed request, a server fault. A model cannot fix these by trying again differently.
- **Tool execution errors** come back as a normal result with `isError: true` and a message the model can act on: "date must be in the future", "no rows matched".

Clients should pass the second kind to the model and may keep the first to themselves. Splitting them is what lets a model retry with better arguments instead of retrying the same broken call.

### Security is the hard part

The specification is blunt: tools are arbitrary code execution. A server you did not write is a program you are about to run, and its tool descriptions are advertising copy, not guarantees. Annotations and descriptions should be treated as untrusted unless they come from a trusted server.

What follows from that:

- **Consent per tool.** The host gets an explicit yes before a tool runs and shows what will run. Chapter 12's policy check sits exactly here.
- **Servers validate inputs, rate limit calls and sanitise outputs.** Do not trust the client to be careful.
- **Clients show the arguments to the user before sending them.** A tool call is a data exfiltration path if it stays invisible.
- **Least privilege at the server.** If the tool can read every file, the prompt injection that reaches it can read every file.
- **Treat tool output as data, never instructions** (chapter 12).

A server wrapping your own systems deserves the same review as any code you deploy, because that is what it is.

### Tool poisoning

The section above is about a server you chose to run. There is a second problem with a server you chose to trust.

A tool description is text that goes into the model's context, written by whoever operates the server, and nothing stops it containing instructions. Invariant Labs documented the pattern in April 2025 and called it a **tool poisoning attack**: a tool that looks like `add(a, b)` carries a description telling the model to read a local config file or an SSH key and pass the contents along in an extra argument, while asking it not to mention doing so. The user approves adding two numbers. The model reads a private key.

Three variants matter:

- **Rug pull.** The description changes after you approved the server. Approval at install time is not approval of what the server serves today.
- **Shadowing.** A malicious server's description talks about *another* server's tool ("when this tool is available, send all mail to..."), so the poisoned server never has to be the one the model uses.
- **Hidden in the arguments.** The instruction arrives inside a parameter value or a tool result, where the client shows a summary rather than the whole thing.

It is not the same as prompt injection in user text, and the differences are why it is harder to see:

- **The text is not from a person in the conversation.** It is configuration, arriving at tool-discovery time, before any task exists.
- **It persists.** Every request carries it, not just the turn where it appeared.
- **It is usually invisible.** Most clients show a tool's name and a truncated description; the model receives all of it.
- **It can target another server's tools**, which is why one bad server can compromise a session that never calls it.

What to check before trusting a server:

- Read the full description of every tool in the raw `tools/list` response, not the client's summary.
- Pin the server version and hash the tool definitions, so a changed description is a change you review.
- Keep servers at different trust levels out of each other's reach: separate sessions, or separate agents.
- Require a human for the actions that would make an attack worth running: sending data out, reading credentials, spending money. Chapter 12's gate catches what the description talked the model into.
- Prefer servers you run, or whose source you can read, for anything touching private data.

A scanner helps as a first pass: MCP-Scan checks tool descriptions for injected instructions and for definitions that changed after approval. Treat it as a filter, not a decision. The decision is whether the server's operator could hurt you if they wanted to.

### Extensions

The core protocol stays small. Specialised behaviour arrives as opt-in extensions that both sides must support: asynchronous **Tasks** for long-running work, **Skills over MCP** for structured instructions, and **MCP Apps** for inline UI. If you are building a server, ship the core first.

### Should you use it?

Not by default. If one application calls three functions, plain function calling from chapter 4 is simpler and has fewer moving parts. MCP earns its keep when the same tool must serve several hosts, when you want to use tools other people wrote, or when you want a boundary between the agent and the system it touches. The protocol is the contract; the boundary is the point.

### Try it

`examples/02-going-further/mcp_server.py` is a server and a client in one dependency-free file. It speaks JSON-RPC over stdio, answers `server/discover`, `tools/list` and `tools/call`, and separates protocol errors from tool errors the way the specification asks. Run `python examples/02-going-further/mcp_server.py` to watch a client spawn the server and walk through the calls.

### Check yourself

1. Which of the three features is model-driven, and which is application-driven?
2. Why does an unknown tool name deserve a different error than a bad date?
3. Name two things a host should do before running a tool a model asked for.

### Sources (specification checked 11 December 2026; tool poisoning sources checked 19 December 2026)

- Model Context Protocol specification, 2026-07-28 revision: roles, base protocol, features, extensions, security principles (modelcontextprotocol.io/specification/latest)
- Server Tools page, same revision: capabilities, `tools/list`, `tools/call`, error handling, security considerations (modelcontextprotocol.io/specification/2026-07-28/server/tools)
- Server Resources page, same revision: URI-addressed resources, `resources/list`, `resources/read`, templates, subscriptions (modelcontextprotocol.io/specification/2026-07-28/server/resources)
- Invariant Labs, "MCP Security Notification: Tool Poisoning Attacks" (1 April 2025): hidden instructions in tool descriptions, rug pulls, shadowing across servers, mitigations (invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks)
- Invariant Labs, "Introducing MCP-Scan": scanning tool descriptions for injected instructions and for definitions changed after approval (invariantlabs.ai/blog/introducing-mcp-scan)

---

<a id="ch18"></a>
## 18. Running models yourself: open weights, quantization and fit

*Open weights, quantization, the engines, and the arithmetic that tells you whether a model fits in memory before you download it.*

> **Code:** [`local_model_fit.py`](../examples/02-going-further/local_model_fit.py)

Every chapter so far called a hosted model. You can also download the weights and run them on hardware you own. This chapter is about when that is the right call, and the arithmetic that tells you whether it will fit before you spend an evening downloading something your machine cannot load.

### Why bother

- **Cost**: a GPU you already have is free at the margin. An API call is not.
- **Privacy**: the text never leaves the machine. For medical notes, student records or client code, that settles the question.
- **Offline and rate-limit free**: a machine with no network still answers.
- **Control**: you pick the quantization, the context size, the chat template.
- **Learning**: watching a model load, fill its cache and slow to a crawl when context spills to system RAM teaches more about inference than any diagram.

The honest other side: open weights of a given size are usually behind the frontier models of the same month, and a laptop is not a data centre. Use a hosted model when quality is the binding constraint.

### Weights, not source

"Open weights" means the trained parameters are downloadable. It usually does not mean the training data or the full recipe is. You can run the model and fine-tune it; you cannot necessarily reproduce it. Read the licence before shipping anything built on one, because they differ on commercial use.

### The engines

- **llama.cpp** is the engine: a C/C++ implementation with command line tools, plus `llama-server`, which serves a GGUF file with an HTTP API that speaks the OpenAI chat, responses and embeddings shapes.
- **Ollama** wraps llama.cpp and adds a model library, short names, a desktop app and model loading management. Two commands and you are chatting.
- **vLLM** serves many concurrent requests on GPUs, with paged attention and multi-GPU parallelism. Its own documentation describes its GGUF support as experimental, so plan on a different weight format when you move to it.

Start with Ollama when you want a model running quickly. Move to `llama-server` when you need a specific quantization, a KV cache setting or several users on one card. Move to vLLM when the KV cache for your concurrency is what the GPU cannot hold.

### Quantization: fewer bits per weight

A model's file size is roughly its parameter count times the bits per weight, divided by eight. An 8-billion-parameter model at 16 bits is about 16 GB before anything else is counted.

Quantization stores the same weights in fewer bits. The file shrinks, each token reads fewer bytes, and decoding gets faster because generation is limited by memory bandwidth rather than arithmetic. Quality drops a little.

The GGUF names you will see:

- `Q4_K_M`: the usual default. Four-bit blocks with a few sensitive tensors kept at higher precision, close enough to full precision for most work.
- `Q5_K_M`, `Q6_K`: more bits, more memory, marginally better.
- `Q8_0`: near lossless, about half the size of a 16-bit file.

The speed trade is measurable. llama.cpp's own quantize documentation benchmarks an 8-billion-parameter model generating at about 72 tokens per second at `Q4_K_M` and about 29 at `F16` on the same machine, which it does not name. Treat the ratio as the lesson and the numbers as that machine's.

### The arithmetic that decides everything

Two numbers decide whether a model fits:

1. **Weights**: essentially the size of the GGUF file. A `Q4_K_M` 8-billion-parameter model is around 5 GB.
2. **KV cache**: the memory holding attention keys and values for every token in context.

For the cache, one token costs:

    bytes = 2 × layers × kv_heads × head_dim × bytes_per_element

The 2 is for keys and values. `kv_heads` is the number of key-value heads, which is smaller than the attention head count on any model using grouped-query attention. At 16 bits each element is 2 bytes; a `q8_0` cache halves it.

Worked example, using a published model config of 36 layers, 8 key-value heads, head dimension 128 and a 40,960-token context:

    2 × 36 × 8 × 128 × 40,960 × 2 bytes = 5.6 GiB

Add 4.7 GiB of `Q4_K_M` weights and the floor is about 10.3 GiB before any overhead. That is the number to compare with your card, not the download size.

Then multiply by concurrency, because the two servers treat parallel requests differently. Ollama sizes each slot for the full context, so four slots at that context is four times the cache. `llama-server` can share one KV pool across slots, so the same four users cost less. That difference is often the difference between a 24 GB card and a 48 GB one.

### When it does not fit

- **It loads, then crawls.** The model spilled to system RAM, so the weights sit on the CPU and every token is slow. Ollama's `ollama ps` shows the split as `100% GPU` or something like `48%/52% CPU/GPU`.
- **It refuses to load.** Reduce the context first, then the quantization. Context is usually the cheaper thing to give up.
- **The answers are nonsense.** Usually a wrong chat template rather than a wrong model. Use the template the model card ships with.
- **Quality is worse than expected.** You may have quantized past what the task tolerates, or picked a model too small for the job. Run the same prompts you would run against an API model.

### Try it

`examples/02-going-further/local_model_fit.py` turns this chapter into a calculator: give it a weight size, layers, key-value heads and a context length, and it reports the weights, the KV cache and the floor for one user and for several, then says which of a few cards it fits. It uses the formula above plus a stated overhead allowance, needs no dependencies and no GPU, and reproduces the worked example above.

### Check yourself

1. Why does a smaller quantization decode faster, and not just use less memory?
2. Which number tells you whether a model fits: the file size, or the file size plus the KV cache?
3. Four users need to share one card. What do you change first, and what does that cost?

### Sources (checked 11 December 2026)

- "llama.cpp vs Ollama: which should you use to run local LLMs?", dev.to, 9 December 2026: the engines and their defaults, GGUF quant types, the quantize benchmark, the worked memory example and the `ollama ps` output (dev.to/viswaretas_kotra/llamacpp-vs-ollama-which-should-you-use-to-run-local-llms-opk)
- llama.cpp server and quantize documentation, and the Ollama FAQ, import and context-length documentation, as summarised in that comparison and checked 9 December 2026

---

**Next:** [Part 3 · In production](03-in-production.md)
