# 22. Tracing an agent run: spans, and how to read them

Chapter 4 gave you the agent loop and chapter 10 said to log every call. A log line per call stops being enough the first time a run makes twenty calls: you cannot tell which turn a line belongs to, which model call asked for the tool, or whether the retry is the same failure. You need the structure of the run, not a list of events. That structure is a trace.

## One run, one trace, one span per call

A **trace** is one run, identified by a `trace_id` that every span in it carries. A **span** is one operation with a start time, an end time, a status and attributes. Each span has a `span_id` and a `parent_span_id`, and those two fields are what turn a pile of spans into a tree.

An agent run is a tree with a regular shape: an agent span, a model-call span under it, the tool spans that call requested under that, then the next model-call span, and so on until the model answers without a tool call. The shape is what you read, not any single line.

## The shape OpenTelemetry defines

The GenAI semantic conventions now live in their own repository, `semantic-conventions-genai`, and every span type there is still marked **Development**. Treat the names as the current shape, not as settled, and keep the mapping in one adapter so a rename is a one-file change.

Three span types cover an agent run:

- **`invoke_agent`**, the agent entry point. `gen_ai.operation.name` is `invoke_agent` (or `invoke_workflow` when your code owns the control flow), `gen_ai.agent.name` is your agent, and the span carries the run's token totals.
- **`gen_ai.client.inference`**, one model call. `gen_ai.operation.name` is `chat`, the span is named `chat {gen_ai.request.model}`, kind `CLIENT`, and it carries `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` and `gen_ai.response.finish_reasons`.
- **`gen_ai.execute_tool`**, one tool call. `gen_ai.operation.name` is `execute_tool`, `gen_ai.tool.name` is the tool, and `gen_ai.tool.call.id` identifies the call.

Errors go on the span that failed: status `ERROR` plus `error.type`. Retries are the interesting case. The convention says a span covers the logical operation *including* automatic retries, which is right for a transport-level retry you do not want to see. When you do want each attempt visible, emit one span per attempt as siblings under the same parent, with the attempt number on the span. Both are honest. A retry span nested *inside* the span that failed is not: it hides the count.

Token accounting needs one rule, or you will double count. `gen_ai.usage.input_tokens` includes cached tokens, and cache reads get their own attribute (`gen_ai.usage.cache_read.input_tokens`). Then pick one: a span either reports its own usage, or it reports the sum of its children, and a span whose children report usage reports nothing itself. The example below uses the second rule for the agent span.

## Four rules that decide whether the trace is worth having

- **One span per model call and per tool call.** A span wrapping three calls cannot tell you which one was slow.
- **The parent is whatever asked.** A tool span's parent is the model call that requested it, not the agent span. Flatten that and you lose the ability to say which step needed the tool.
- **The failed attempt keeps its own span and its `error.type`.** A run that recovered can still end `OK`; the failure stays visible in the tree.
- **No prompt text, tool output or keys in attributes.** Ids, model name, token counts, durations, error types. Content belongs in your own store behind a pointer, for cost and for privacy.

## Reading a trace: five questions

1. **What failed?** Every span with status `ERROR`, with the names of its ancestors, outermost first.
2. **Who asked for it?** The parent tells you the step and the model call.
3. **Did it recover, and how?** A sibling retry that succeeded says one attempt failed. A nested retry hides that there were two.
4. **Where did the tokens go?** Compare input tokens across the model calls. A jump of a few thousand between call two and call three is usually a tool result pasted in whole.
5. **Where did the time go?** The longest chain, not the longest span. A 900 ms model call inside a 2.4 s run is 37 percent of it; five 300 ms tool calls in a row are the rest.

## What a trace shows that logs do not

- The same tool called twice with different arguments: the model rewrote its query, which is a prompt problem, not a tool problem.
- Input tokens climbing every turn while the run makes no progress: context growth (chapter 19).
- A retry that succeeded sitting next to a retry that did not, under one model call.

## Try it

`examples/03-in-production/trace_run.py` runs offline. It records a scripted run as a span tree in the OpenTelemetry shape: an agent span, three model calls, a `search_docs` call, a `lookup_order` call that fails once and succeeds on its retry. It prints the tree, then reads it: the failure with its path, the token total counted once (3,920 in, 285 out), the rollup check, and the slowest chain. `python trace_run.py --json` prints the same spans as OTLP JSON, which is what you would post to a collector. The recorder is about sixty lines, so you can see every field that matters.

## Check yourself

1. A tool fails and its retry succeeds. Where do the two attempts sit in the tree, and what status should the agent span get?
2. Why does a parent span that reports token totals need a rule about its children?
3. You already log every call. Name two questions the trace answers that the logs cannot.

## Sources (checked 15 December 2026)

- OpenTelemetry GenAI agent spans: `invoke_agent` and `invoke_workflow`, span name format, agent attributes, Development status (github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md)
- OpenTelemetry GenAI client inference spans: `chat {gen_ai.request.model}` naming, input tokens including cached tokens, the cache-read breakdown (github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/client-inference.md)
- OpenTelemetry GenAI tool execution spans: `gen_ai.execute_tool`, `gen_ai.tool.name`, retries covered by one span (github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/execute-tool.md)
