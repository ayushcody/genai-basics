# Examples

Small, runnable scripts that demonstrate the concepts from the guide. No frameworks, so every step is visible.

The scripts sit in five folders, one per part of the guide, matching the five documents in [`../docs`](../docs/README.md). The chapter number in the tables below is the chapter in that document.

## Setup

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your-key-here"
export OPENAI_MODEL="a-current-chat-model"  # see platform.openai.com/docs/models
```

The scripts use the OpenAI Python client. You can point them at an OpenAI-compatible endpoint by setting `OPENAI_BASE_URL`, but the endpoint must serve your chosen chat model, and `simple_rag.py` also needs the `text-embedding-3-small` embedding model there (or edit the model name in `embed()`).

## Scripts

### Part 1: Foundations (chapters 1-7)

| Script | Chapter | Shows |
| --- | --- | --- |
| [`01-foundations/basic_chat.py`](01-foundations/basic_chat.py) | 1, 2 | A minimal API call: messages and token usage |
| [`01-foundations/structured_output.py`](01-foundations/structured_output.py) | 2 | JSON schema responses: reliable structured data instead of prose |
| [`01-foundations/simple_rag.py`](01-foundations/simple_rag.py) | 3 | The full RAG pipeline (chunk, embed, retrieve, answer) with no vector DB |
| [`01-foundations/tool_agent.py`](01-foundations/tool_agent.py) | 4 | A function-calling agent loop: tool schemas, think-act-observe, step limits |

### Part 2: Going further (chapters 8-18)

| Script | Chapter | Shows |
| --- | --- | --- |
| [`02-going-further/embedding_search.py`](02-going-further/embedding_search.py) | 9 | Vectors, cosine similarity, keyword plus vector ranking merged with reciprocal rank fusion; runs offline with no key |
| [`02-going-further/retry_with_backoff.py`](02-going-further/retry_with_backoff.py) | 10 | Retry transient errors with exponential backoff and jitter; no dependencies |
| [`02-going-further/voice_latency.py`](02-going-further/voice_latency.py) | 11 | A voice-agent latency budget and silence-based end-of-turn detection; runs offline |
| [`02-going-further/tool_policy.py`](02-going-further/tool_policy.py) | 12 | Allow, deny or ask-for-approval checks before an agent tool runs, with an audit log; runs offline |
| [`02-going-further/extract_validate.py`](02-going-further/extract_validate.py) | 13 | Extract structured data from a document, validate it with code (fields, dates, totals), retry once, then hand off to a human; runs offline with a fake model |
| [`02-going-further/prompt_spec.py`](02-going-further/prompt_spec.py) | 15 | Build image prompts as a shot list, flag vague ones, vary one knob at a time; runs offline |
| [`02-going-further/diff_review.py`](02-going-further/diff_review.py) | 16 | Checklist for reviewing AI-written diffs: deleted tests, secrets, debug prints, oversize changes; runs offline |
| [`02-going-further/mcp_server.py`](02-going-further/mcp_server.py) | 17 | A minimal MCP server and a client that drives it over stdio: JSON-RPC messages, protocol errors versus tool errors; runs offline |
| [`02-going-further/local_model_fit.py`](02-going-further/local_model_fit.py) | 18 | Weights plus KV cache arithmetic: whether an open-weight model fits, for one user and for several; runs offline |

### Part 3: In production (chapters 19-31)

| Script | Chapter | Shows |
| --- | --- | --- |
| [`03-in-production/context_budget.py`](03-in-production/context_budget.py) | 19 | A token budget by role, clearing old tool results, compaction that keeps constraints, and a memory file; runs offline |
| [`03-in-production/agentic_rag.py`](03-in-production/agentic_rag.py) | 20 | Decompose, search, rerank, answer with a quote per claim, verify the quotes, abstain when nothing supports the question; runs offline |
| [`03-in-production/browser_agent.py`](03-in-production/browser_agent.py) | 21 | A computer-use loop against a fake page: stale refs refused, irreversible steps gated, finish claims verified against state; runs offline |
| [`03-in-production/trace_run.py`](03-in-production/trace_run.py) | 22 | One agent run as an OpenTelemetry-shaped span tree: model calls, tool spans, a failed call with its sibling retry, token rollup, and the reading functions that find the failure and the slowest chain; runs offline |
| [`03-in-production/prompt_cache.py`](03-in-production/prompt_cache.py) | 23 | Cache-friendly prompt layout with one breakpoint, the write premium against the read discount, the break-even hit rate, and a batch routing rule; runs offline |
| [`03-in-production/agent_memory.py`](03-in-production/agent_memory.py) | 24 | A memory store with a write policy, merge on duplicate, supersede on contradiction with history kept, TTL expiry, and recall that stops at a token budget; runs offline |
| [`03-in-production/trajectory_eval.py`](03-in-production/trajectory_eval.py) | 25 | One gold trajectory and three recorded runs: tool precision and recall, plan scored apart from execution, pass^k over recorded runs, and a judge calibrated against human labels with its disagreements listed; runs offline |
| [`03-in-production/durable_run.py`](03-in-production/durable_run.py) | 26 | A journal-backed runner that survives a crash: write-ahead steps, resume that skips completed work, idempotency keys for a charge, a spend ceiling, a parked approval, and a corrupted journal that fails loudly; runs offline |
| [`03-in-production/schema_guard.py`](03-in-production/schema_guard.py) | 27 | A schema, a validator and a repair loop: strict mode, field paths in errors, a business rule the schema cannot express, and a refusal instead of junk; runs offline |
| [`03-in-production/model_router.py`](03-in-production/model_router.py) | 28 | Capability-first routing, a price cascade, escalation versus fallback, cost per attempt, and a threshold sweep showing cost and wrong answers move in opposite directions; runs offline |
| [`03-in-production/multi_agent.py`](03-in-production/multi_agent.py) | 29 | A lead that plans, workers that return claims with sources, a merge that keeps both sides of a disagreement, declared gaps, a worker budget, and the single-agent baseline for comparison; runs offline |
| [`03-in-production/approval_gate.py`](03-in-production/approval_gate.py) | 30 | Risk tiers, an approval token bound to its arguments, single use, expiry that denies by default, and batching three prompts into one; runs offline |
| [`03-in-production/privacy_pipeline.py`](03-in-production/privacy_pipeline.py) | 31 | Redaction with Luhn-checked cards, a token map restored on the way back, an allowlist for outgoing fields, a content-free log line, and a retention purge; runs offline |

### Part 4: Evaluation and safety (chapters 32-39)

| Script | Chapter | Shows |
| --- | --- | --- |
| [`04-evaluation-and-safety/rag_eval.py`](04-evaluation-and-safety/rag_eval.py) | 32 | A golden set with graded relevance, recall@k, precision@k, MRR and nDCG, citation checks that need no model, and a gate that fails on retrieval before it fails on answers; runs offline |
| [`04-evaluation-and-safety/doc_pipeline.py`](04-evaluation-and-safety/doc_pipeline.py) | 33 | OCR blocks into reading order, anchored field extraction, amounts in minor units, checks the document implies about itself, and a review queue with page provenance; runs offline |
| [`04-evaluation-and-safety/online_eval.py`](04-evaluation-and-safety/online_eval.py) | 34 | A judge threshold calibrated against human labels, Wilson bounds on a refusal rate, and PSI drift with an alert policy; runs offline |
| [`04-evaluation-and-safety/redteam_suite.py`](04-evaluation-and-safety/redteam_suite.py) | 35 | Seven attacks and four benign cases against the same app under three policies, scored on attack success and benign pass rate together; runs offline |
| [`04-evaluation-and-safety/tool_design.py`](04-evaluation-and-safety/tool_design.py) | 36 | Two catalogs of the same five tools: a linter for vague names, missing triggers, untyped blobs and undocumented errors, then tool selection scored on ten requests against both; runs offline |
| [`04-evaluation-and-safety/sandbox_policy.py`](04-evaluation-and-safety/sandbox_policy.py) | 37 | Generated code as untrusted input: an AST policy check, then a capped subprocess (wall clock, scrubbed env, own directory, output ceiling), then the artefact verified instead of the claim; runs offline |
| [`04-evaluation-and-safety/credential_broker.py`](04-evaluation-and-safety/credential_broker.py) | 38 | Scoped, short-lived, audience-bound tokens: issuance as the intersection of request and grant, escalation refused rather than clamped, revocation, an audit trail with no secrets, and the blast radius of a leak; runs offline |
| [`04-evaluation-and-safety/synthetic_cases.py`](04-evaluation-and-safety/synthetic_cases.py) | 39 | A seeded generator over a corpus, then a filter funnel (answerable, no leaked answer, no near-duplicate, intent balance), coverage against a hand-written set, and a review sample; runs offline |

### Part 5: December 2026 frontier (chapters 40-47)

| Script | Chapter | Shows |
| --- | --- | --- |
| [`05-frontier-2026/oversight_agent.py`](05-frontier-2026/oversight_agent.py) | 40 | Rules first and a judge for the residue: allow, ask and deny verdicts, taint on content from outside the conversation, an audit line with no payload, and a digest that cannot lose a count or swallow an escalation; runs offline |
| [`05-frontier-2026/decision_gate.py`](05-frontier-2026/decision_gate.py) | 41 | A scored labelled set, a reliability table, a threshold set from the cost of each mistake, an abstain band around the scores that mean nothing, and the expected cost of two cuts side by side; runs offline |
| [`05-frontier-2026/looped_block.py`](05-frontier-2026/looped_block.py) | 42 | Stored against executed layers, parameters against compute, and KV for a context: a looped layout against a stacked model of the same depth; runs offline |
| [`05-frontier-2026/fleet_budget.py`](05-frontier-2026/fleet_budget.py) | 43 | A fleet governor with a per task ceiling, a fleet ceiling, a concurrency cap and lease based claims, plus the halt, the reclaim and the cost per accepted change; runs offline |
| [`05-frontier-2026/turn_budget.py`](05-frontier-2026/turn_budget.py) | 44 | One task at three effort settings: cost per task beside cost per accepted task, a per-turn cap and the retry it forces, and the tokens a resume re-bills as input; runs offline |
| [`05-frontier-2026/duplex_voice.py`](05-frontier-2026/duplex_voice.py) | 45 | Turn detection against a duplex loop on a 20 ms timeline: response gap, talk-over, words lost, a threshold sweep, and a filler before a tool call; runs offline |
| [`05-frontier-2026/runtime_readiness.py`](05-frontier-2026/runtime_readiness.py) | 46 | Seven gates a managed agent runtime has to pass, hard ones separated from soft ones, and one failed turn under durable and non-durable execution with and without idempotency; runs offline |
| [`05-frontier-2026/containment_drill.py`](05-frontier-2026/containment_drill.py) | 47 | An egress allowlist, a metadata endpoint, a DNS tunnelling shape and a large upload, then a drill that contains on the first signal and reports hosts reached, bytes out and what it refused; runs offline |


### Part 6: January 2027 (chapters 48-51)

| Script | Chapter | Shows |
| --- | --- | --- |
| [`06-january-2027/spec_decode.py`](06-january-2027/spec_decode.py) | 48 | Acceptance length from a per-position acceptance probability, one decode step priced against a plain decoder, draft length and batch sweeps, and the draft size that sets break-even; runs offline |
| [`06-january-2027/training_budget.py`](06-january-2027/training_budget.py) | 49 | 6 x active x tokens, chip-hours from MFU, wall-clock days, the dollar bill, cost per million training tokens, tokens per parameter, and the utilization a fixed budget demands; runs offline |
| [`06-january-2027/distill_budget.py`](06-january-2027/distill_budget.py) | 50 | What labels, training and evaluation cost, the per-decision saving and the break-even, and Wilson bounds showing whether the eval set can tell the student from the teacher's noise floor; runs offline |
| [`06-january-2027/instruction_file.py`](06-january-2027/instruction_file.py) | 51 | What an instruction file costs per turn and per run, three file lengths priced side by side, a rule parser, per-rule pass rates with a lower bound, and the rules that have no check at all; runs offline |

[`test_examples.py`](test_examples.py) holds the offline tests for all of them: `python test_examples.py`.

Run them, then break them: drop the context instruction, remove a chunk. Watching a working example fail teaches more than a second reading.

## Verification status

The scripts require API credentials and an OPENAI_MODEL value to make live calls; without them they stop before any API request. They intentionally do not hardcode a chat model, because model availability changes over time. The non-network logic (chunking, retrieval ordering, similarity math, prompt construction, safe arithmetic, agent loop control, JSON parsing, request shapes, JSON-RPC dispatch, memory arithmetic, context budgeting, citation checking, browser-agent policy and verification, span-tree attribution and token rollup, cache layout and cost arithmetic, memory merge, supersede, TTL and recall budget, trajectory scoring, pass^k and judge calibration, journal replay, idempotent retry, spend ceiling and journal integrity, schema validation and repair, routing cost and thresholds, fan-out merging and gaps, approval binding and expiry, redaction and retention, retrieval metrics and citation checking, reading order and document checks, judge calibration, Wilson bounds and PSI, red-team scoring, tool linting and selection scoring, sandbox policy and run caps, token scoping and revocation, the synthetic case funnel, oversight verdicts and digest integrity, threshold and calibration arithmetic, looped layer arithmetic, fleet claims and ceilings, per-turn and per-task cost arithmetic, duplex turn-taking metrics, runtime gates and duplicate writes, containment decisions and drill reporting, speculative acceptance and break-even arithmetic, training budget arithmetic, distillation cost and interval arithmetic, and instruction-file cost and rule scoring) is covered by `test_examples.py`, which runs offline against the `openai` Python SDK v3.51 with mocked API responses. Live API calls themselves were not executed while preparing this repo.

Neither script sends a temperature parameter. If you experiment with it, first check whether your chosen model supports it. Endpoint compatibility also depends on support for Chat Completions and the message roles used here.