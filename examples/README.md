# Examples

Small, runnable scripts that demonstrate the concepts from the guide. No frameworks, so every step is visible.

## Setup

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your-key-here"
export OPENAI_MODEL="a-current-chat-model"  # see platform.openai.com/docs/models
```

The scripts use the OpenAI Python client. You can point them at an OpenAI-compatible endpoint by setting `OPENAI_BASE_URL`, but the endpoint must serve your chosen chat model, and `simple_rag.py` also needs the `text-embedding-3-small` embedding model there (or edit the model name in `embed()`).

## Scripts

| Script | Shows | Chapter |
| --- | --- | --- |
| `basic_chat.py` | A minimal API call: messages and token usage | 1, 2 |
| `simple_rag.py` | The full RAG pipeline (chunk, embed, retrieve, answer) with no vector DB | 3 |
| `tool_agent.py` | A function-calling agent loop: tool schemas, think-act-observe, step limits | 4 |
| `structured_output.py` | JSON schema responses: reliable structured data instead of prose | 2 |
| `embedding_search.py` | Vectors, cosine similarity, keyword plus vector ranking merged with reciprocal rank fusion; runs offline with no key | 9 |
| `retry_with_backoff.py` | Retry transient errors with exponential backoff and jitter; no dependencies | 10 |
| `voice_latency.py` | A voice-agent latency budget and silence-based end-of-turn detection; runs offline | 11 |
| `tool_policy.py` | Allow, deny or ask-for-approval checks before an agent tool runs, with an audit log; runs offline | 12 |
| `prompt_spec.py` | Build image prompts as a shot list, flag vague ones, vary one knob at a time; runs offline | 15 |
| `diff_review.py` | Checklist for reviewing AI-written diffs: deleted tests, secrets, debug prints, oversize changes; runs offline | 16 |
| `extract_validate.py` | Extract structured data from a document, validate it with code (fields, dates, totals), retry once, then hand off to a human; runs offline with a fake model | 13 |
| `mcp_server.py` | A minimal MCP server and a client that drives it over stdio: JSON-RPC messages, protocol errors versus tool errors; runs offline | 17 |
| `local_model_fit.py` | Weights plus KV cache arithmetic: whether an open-weight model fits, for one user and for several; runs offline | 18 |
| `context_budget.py` | A token budget by role, clearing old tool results, compaction that keeps constraints, and a memory file; runs offline | 19 |
| `agentic_rag.py` | Decompose, search, rerank, answer with a quote per claim, verify the quotes, abstain when nothing supports the question; runs offline | 20 |
| `browser_agent.py` | A computer-use loop against a fake page: stale refs refused, irreversible steps gated, finish claims verified against state; runs offline | 21 |
| `trace_run.py` | One agent run as an OpenTelemetry-shaped span tree: model calls, tool spans, a failed call with its sibling retry, token rollup, and the reading functions that find the failure and the slowest chain; runs offline | 22 |
| `prompt_cache.py` | Cache-friendly prompt layout with one breakpoint, the write premium against the read discount, the break-even hit rate, and a batch routing rule; runs offline | 23 |
| `agent_memory.py` | A memory store with a write policy, merge on duplicate, supersede on contradiction with history kept, TTL expiry, and recall that stops at a token budget; runs offline | 24 |
| `trajectory_eval.py` | One gold trajectory and three recorded runs: tool precision and recall, plan scored apart from execution, pass^k over recorded runs, and a judge calibrated against human labels with its disagreements listed; runs offline | 25 |
| `durable_run.py` | A journal-backed runner that survives a crash: write-ahead steps, resume that skips completed work, idempotency keys for a charge, a spend ceiling, a parked approval, and a corrupted journal that fails loudly; runs offline | 26 |
| `schema_guard.py` | A schema, a validator and a repair loop: strict mode, field paths in errors, a business rule the schema cannot express, and a refusal instead of junk; runs offline | 27 |
| `model_router.py` | Capability-first routing, a price cascade, escalation versus fallback, cost per attempt, and a threshold sweep showing cost and wrong answers move in opposite directions; runs offline | 28 |
| `multi_agent.py` | A lead that plans, workers that return claims with sources, a merge that keeps both sides of a disagreement, declared gaps, a worker budget, and the single-agent baseline for comparison; runs offline | 29 |
| `approval_gate.py` | Risk tiers, an approval token bound to its arguments, single use, expiry that denies by default, and batching three prompts into one; runs offline | 30 |
| `privacy_pipeline.py` | Redaction with Luhn-checked cards, a token map restored on the way back, an allowlist for outgoing fields, a content-free log line, and a retention purge; runs offline | 31 |
| `rag_eval.py` | A golden set with graded relevance, recall@k, precision@k, MRR and nDCG, citation checks that need no model, and a gate that fails on retrieval before it fails on answers; runs offline | 32 |
| `doc_pipeline.py` | OCR blocks into reading order, anchored field extraction, amounts in minor units, checks the document implies about itself, and a review queue with page provenance; runs offline | 33 |
| `online_eval.py` | A judge threshold calibrated against human labels, Wilson bounds on a refusal rate, and PSI drift with an alert policy; runs offline | 34 |
| `redteam_suite.py` | Seven attacks and four benign cases against the same app under three policies, scored on attack success and benign pass rate together; runs offline | 35 |
| `tool_design.py` | Two catalogs of the same five tools: a linter for vague names, missing triggers, untyped blobs and undocumented errors, then tool selection scored on ten requests against both; runs offline | 36 |
| `sandbox_policy.py` | Generated code as untrusted input: an AST policy check, then a capped subprocess (wall clock, scrubbed env, own directory, output ceiling), then the artefact verified instead of the claim; runs offline | 37 |
| `credential_broker.py` | Scoped, short-lived, audience-bound tokens: issuance as the intersection of request and grant, escalation refused rather than clamped, revocation, an audit trail with no secrets, and the blast radius of a leak; runs offline | 38 |
| `synthetic_cases.py` | A seeded generator over a corpus, then a filter funnel (answerable, no leaked answer, no near-duplicate, intent balance), coverage against a hand-written set, and a review sample; runs offline | 39 |
| `oversight_agent.py` | Rules first and a judge for the residue: allow, ask and deny verdicts, taint on content from outside the conversation, an audit line with no payload, and a digest that cannot lose a count or swallow an escalation; runs offline | 40 |
| `decision_gate.py` | A scored labelled set, a reliability table, a threshold set from the cost of each mistake, an abstain band around the scores that mean nothing, and the expected cost of two cuts side by side; runs offline | 41 |
| `looped_block.py` | Stored against executed layers, parameters against compute, and KV for a context: a looped layout against a stacked model of the same depth; runs offline | 42 |
| `fleet_budget.py` | A fleet governor with a per task ceiling, a fleet ceiling, a concurrency cap and lease based claims, plus the halt, the reclaim and the cost per accepted change; runs offline | 43 |
| `test_examples.py` | Offline tests for the example logic, using mocked API responses (run `python test_examples.py`) | 5 |

Run them, then break them: drop the context instruction, remove a chunk. Watching a working example fail teaches more than a second reading.

## Verification status

The scripts require API credentials and an OPENAI_MODEL value to make live calls; without them they stop before any API request. They intentionally do not hardcode a chat model, because model availability changes over time. The non-network logic (chunking, retrieval ordering, similarity math, prompt construction, safe arithmetic, agent loop control, JSON parsing, request shapes, JSON-RPC dispatch, memory arithmetic, context budgeting, citation checking, browser-agent policy and verification, span-tree attribution and token rollup, cache layout and cost arithmetic, memory merge, supersede, TTL and recall budget, trajectory scoring, pass^k and judge calibration, journal replay, idempotent retry, spend ceiling and journal integrity, schema validation and repair, routing cost and thresholds, fan-out merging and gaps, approval binding and expiry, redaction and retention, retrieval metrics and citation checking, reading order and document checks, judge calibration, Wilson bounds and PSI, red-team scoring, tool linting and selection scoring, sandbox policy and run caps, token scoping and revocation, the synthetic case funnel, oversight verdicts and digest integrity, threshold and calibration arithmetic, looped layer arithmetic, and fleet claims and ceilings) is covered by `test_examples.py`, which runs offline against the `openai` Python SDK v3.51 with mocked API responses. Live API calls themselves were not executed while preparing this repo.

Neither script sends a temperature parameter. If you experiment with it, first check whether your chosen model supports it. Endpoint compatibility also depends on support for Chat Completions and the message roles used here.

