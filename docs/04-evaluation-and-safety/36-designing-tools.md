# 36. Designing tools an agent can use: names, descriptions and errors

Chapter 4 shows the mechanics of a tool call and chapter 17 shows how tools travel over a protocol. Neither answers the question that decides whether your agent works: given five tools, can a model tell which one to call, and does it know what to put in it?

The model does not read your documentation site, your OpenAPI spec comments or your team's wiki. It reads the name, the description, the parameter schema and, after a failure, the error text. Everything else is invisible. Tool design is the work of writing those four things for a reader that has no context and no patience.

## What the model actually sees

For each tool, roughly:

```
name: find_order
description: "Look up one order by its id. Use when ... Do not use for ..."
parameters: {order_id: {type: string, description: "digits only, e.g. 4471"}}
```

That is the whole interface. If two tools have descriptions that could describe either one, the model is choosing on vibes, and the same request will route differently on different days.

## The five failures that cost calls

1. **A name that names nothing.** `manage_orders`, `process`, `lookup`, `notify`. A name should be a verb and an object, in the vocabulary the user uses: `find_order`, `refund_order`, `check_stock`.
2. **No trigger.** "Handles order operations" does not say when to reach for it. Write "Use when the customer asks where an order is, what it contains, or when it was delivered."
3. **No boundary.** The second sentence matters as much as the first: "Do not use for money back: that is `refund_order`." Without a boundary, two tools with adjacent jobs steal each other's calls.
4. **The untyped blob.** `{"options": {"type": "object"}}` asks the model to invent a structure it has never seen. Name each field, type it, give units and an example value.
5. **Silence on failure.** A tool that returns `{"error": "500"}` teaches the model nothing, so it retries the same call. A tool that returns `not_found: no order with that id, ask the customer to check the number` gives the model its next step.

## A description that works

Four sentences, in this order:

- what it does, in one clause;
- when to use it, in the user's words;
- when to use something else instead, naming that tool;
- what comes back, and how it fails.

```
find_order: Look up one order by its id. Use when the customer asks where an
order is, what it contains, or when it was delivered. Do not use for money
back: that is refund_order. Returns status, items, delivery date and tracking
link. Errors: not_found (no order with that id), forbidden (another customer's
order).
```

## Parameters

- **Type everything.** `amount` as an integer in minor units, not "the amount". Say which unit in the description.
- **Prefer an enum to a string** when the values are known: `"urgency": {"enum": ["normal", "urgent"]}`.
- **No boolean traps.** A `force: true` flag is a decision the model cannot make well. If a flag is needed, make it a named mode.
- **One job per parameter.** A `data` object with four unrelated fields is four parameters wearing a coat.
- **Defaults instead of questions.** `limit` with a default of 5 saves a round trip and bounds the result.

## Results are part of the interface

A tool that returns 40 fields and 200 rows spends your context on data nobody asked for (chapter 19). Return what the next step needs, cap the list, and say how to get more:

```
{"orders": [...5 rows...], "count": 5, "next_cursor": "4471"}
```

If the tool moved money or sent something, return the identifier of what it created. The model can then cite it instead of paraphrasing it, and you can check it later.

## Error text is an instruction

Three rules, and they are all about the next turn:

- **Say what went wrong in the tool's own vocabulary**: `not_refundable: outside the 15 day window`.
- **Say what to do next** when you know: `unknown_product: no match, ask the customer to rephrase`.
- **Never return a stack trace.** It leaks your internals (chapter 31) and tells the model nothing actionable.

A tool error is a normal turn in the loop, not an exception. The agent should be able to recover from most of them without a human.

## Measure it, do not feel it

`examples/04-evaluation-and-safety/tool_design.py` lints two catalogs of the same five capabilities and then scores tool selection on ten requests with a scripted stand-in for the model:

| Catalog | Lint findings | Accuracy | Abstained | Wrong tool |
| --- | --- | --- | --- | --- |
| vague | 39 | 0% | 5 | 5 |
| careful | 0 | 80% | 1 | 1 |

The vague catalog scored zero not because it is unlucky but because every request that mentions "order" landed on `manage_orders`, and four requests found no tool at all. The careful catalog gets eight of ten, and the two misses are informative:

- "i want my money back for order 2210" went to `find_order`, because the stand-in scores word overlap and both tools mention "order". A tie goes to whichever tool the catalog lists first, which is exactly the kind of silent rule that makes routing feel random in production.
- "connect me to a person" found nothing: the tool says "asks for a person", the user said "connect me to a person", and overlap alone cannot bridge that. A real model does better at paraphrase, and this is the ceiling of the stand-in, not of the model.

That is why the fixture matters more than the score. Ten cases is a smoke test. Write a fixture file of real requests from your logs, with the tool a human would have called, and run it every time a description changes. Score arguments separately: a tool can be chosen correctly and called with a missing unit.

## How many tools

Selection accuracy falls as the list grows, and the fall is not gentle past a few dozen. Two moves that help more than a bigger prompt:

- **Route first.** A cheap classifier or a keyword rule picks one of three groups, then the model sees five tools, not thirty.
- **Cut tools nobody calls.** Every unused tool is context and a chance to be chosen by mistake. The logs tell you which ones those are.

## Try it

`examples/04-evaluation-and-safety/tool_design.py` runs offline. Break it: delete the "do not use" sentence from `refund_order` and watch the refund requests start landing on `find_order`. Then add a sixth tool that overlaps with `check_stock` and see whether the lint or the selection score notices first.

## Check yourself

1. A tool returns `{"error": "invalid"}`. What has the model learned, and what should the tool have said?
2. Why is "use when the customer asks about their order" a worse trigger than naming the three questions it covers?
3. Your catalog has 40 tools and routing is flaky. Name the two changes that fix more than prompt tuning.
4. Tool selection accuracy is 80%. What else has to be true before the agent's task success is 80%?

## Sources (checked 25 December 2026)

- OpenAI API documentation, function calling guide (platform.openai.com/docs/guides/function-calling): tool definitions, parameter schemas and how tool results and errors are returned to the model.
- Anthropic, tool use with Claude (docs.claude.com/en/docs/agents-and-tools/tool-use/overview): writing tool descriptions that state when to use a tool, and how tool results enter the conversation.
