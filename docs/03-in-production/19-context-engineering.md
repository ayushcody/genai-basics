# 19. Context engineering: what actually goes in the window

Every chapter so far assumed you could put what you need into the prompt. A long agent run breaks that assumption. Tool results, the model's own reasoning, files it read and pages it fetched all pile up, and the window fills with history instead of signal. Managing that pile has a name now: **context engineering**.

## The window is finite in practice, not just on paper

Chapter 1 said the context window is the model's working memory. Two things make it smaller than the number on the model card:

- **Quality falls as input grows.** Chroma tested 18 models, including the frontier ones, and found performance degrades as input length increases, unevenly and even on simple tasks. They call it context rot. Passing a needle-in-a-haystack test does not mean the model reads 200,000 tokens as carefully as 2,000.
- **You pay for it every turn.** The whole history is re-sent with each call, so a long conversation is a bill that grows with every message (chapter 10).

The discipline that follows: keep the smallest set of high-signal tokens that still gets the job done.

## Measure where the tokens go

Before you optimise, print the budget: system prompt, tool definitions, conversation, tool results, retrieved documents, and the reserve you need for the answer. The distribution usually surprises people. Tool schemas are a fixed cost paid on every call, and a large toolset is a large tax; one current computer-use toolset ships 17 member tools (chapter 21). Tool results are the fastest-growing part, because a single file read can be bigger than the entire conversation so far.

## Three levers

- **Compaction** summarises the whole transcript when it nears the limit and continues from the summary. It is lossy by design. The skill is deciding what survives: decisions and their reasons, constraints, open questions, identifiers, what has been tried and failed, and the user's exact words where wording matters.
- **Tool-result clearing** is the sub-transcript version: replace old tool output with a short placeholder and keep the record that the call happened. File contents and API responses are usually re-fetchable, so this is the cheapest, safest lever you have. Clear the payload, keep the trace.
- **Memory** is note-taking outside the window: the agent writes down what it learned and reads it back after a reset. You own the storage, so you decide what persists and for how long.

One more, structural rather than textual: **subagents**. Give a side task its own context window and return only the result. The parent's window stays clean, and the subagent's mess dies with it.

## What to keep when you compact

Keep the things that are expensive to rediscover:

- decisions and why they were made
- constraints ("do not touch the billing module")
- open questions
- identifiers: file paths, ticket ids, versions, URLs
- failed attempts, so the agent does not repeat them

Drop restated reasoning, tool chatter and raw payloads. A summary that reads well but loses the constraint is worse than no summary at all.

## Three ways compaction fails

A 2026 survey of context compression for agents sorts the failures usefully:

- **Before compressing**: the wrong decision about when to compress, or what to keep. Usually a policy that fires on token count alone, mid-task, right before the detail matters.
- **During**: information loss. The summary is faithful to the gist and drops the one number that mattered.
- **After**: the agent can no longer reach what was dropped, because nothing points back to it.

The third one is a design fix, not a modelling fix. Whenever you drop something, leave a pointer: the path, the URL, the tool name, the query that fetched it. Then "cleared" means "re-fetchable", not "gone".

## Test the task, not the summary

A compaction prompt that produces a good-looking summary can still break the run. Check the things that matter:

- Run the same long task after compaction and assert the constraint still holds at step 40.
- Log tokens per part each turn and warn when you cross a share of the usable window, say 60 percent, instead of waiting for the hard limit.
- Keep one golden long task with a late, load-bearing detail in it. If compaction loses it, that test tells you.

## Try it

`examples/03-in-production/context_budget.py` runs offline. It builds a long transcript, prints the budget by role, then applies the two levers in order: clearing old tool results, then compacting. In the demo the same conversation goes from about 3,650 tokens to 860 to 656, and the constraint from the first message survives. The summariser there is rule-based on purpose, so you can see exactly what it keeps; swapping it for a model call changes nothing else.

## Check yourself

1. Why can answers get worse as the context grows, even below the limit?
2. Which lever is the safest for old tool output, and why is it safer than a summary?
3. What must survive compaction, and how would you test that it did?

## Sources (checked 13 December 2026)

- Chroma, "Context Rot: How Increasing Input Tokens Impacts LLM Performance": 18 models, degradation that varies with input length even on simple tasks (trychroma.com/research/context-rot)
- Anthropic Claude Cookbook, "Context engineering: memory, compaction, and tool clearing", March 2026: the three levers, subagents, and what a compaction summary should preserve (platform.claude.com/cookbook/tool-use-context-engineering-context-engineering-tools)
- "Context Compression for LLM Agents: A Survey of Methods, Failure Modes, and Evaluation", EMNLP 2026: the pre-compression, in-compression and post-compression failure classes (aclanthology.org/2026.emnlp-main.2396.pdf)
