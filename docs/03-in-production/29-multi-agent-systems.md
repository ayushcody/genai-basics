# 29. Multi-agent systems: supervisors, handoffs and when not to

Chapter 4 ended with a short section on multi-agent setups. This chapter is the longer version, because splitting work across agents is the most oversold pattern in the field and one of the most useful when it fits. The rule that keeps it honest: a second agent has to buy something a second turn in the same loop could not.

## Three shapes, three reasons

- **Supervisor and workers.** A lead agent plans, hands each piece to a worker, and merges the results. It fits when the pieces are independent and each one needs its own context window: read these twelve documents, one worker per document. The lead never sees the documents, only the findings with their sources.
- **Handoff.** One agent routes a conversation or a task to a specialist and steps back: a billing question goes to the billing agent, which then owns the conversation. It fits when the specialists need different tools, different instructions, or different permissions.
- **Pipeline.** Fixed stages, each with its own prompt: extract, then validate, then summarise, then check. This is barely multi-agent, and that is the point. If the stages never branch, a pipeline of ordinary functions is easier to test than a conversation between agents.

What all three share is a **contract** between the agents: a task message in, a result message out. Write it down the way you would write an API. Status, artifacts, sources, and what to do when there is nothing to report. A worker that returns "done" with no artifacts is a worker whose output the lead will invent.

## What it costs, in numbers

Anthropic published the numbers from their research system, and they are worth remembering: in their data, agents use about 4 times the tokens of a chat interaction, and multi-agent systems about 15 times. They also found that token usage was one of three factors that explained 95 percent of the performance variance on a hard browsing benchmark. Multi-agent works partly because it spends tokens: more context windows, more attempts, more chances to find the thing.

That is the trade in one line. If the task is worth 15 times the tokens, split it. If it is a question about one document, do not.

The example in this chapter is much smaller than that system, and the ratio is smaller too: 3,700 tokens for the supervisor against 2,700 for a single agent reading the same three documents, about 1.4 times. The supervisor caught a contradiction between two documents. The single agent, reading everything in one window, reported one of the two values and never noticed the disagreement.

## The lead has to verify, not summarise

The failure that makes multi-agent systems look bad is the telephone game: worker summarises document, lead summarises the summaries, the final answer is a summary of a summary with nothing checkable left. Two habits prevent it:

- **Every claim carries its source and its quote.** The lead merges claims, not prose. When two claims about the same field disagree, the disagreement is the finding, and both sides keep their sources.
- **The lead checks the shape of what came back.** Empty artifact, missing source, a worker that answered a different question: treat it as a gap and say so in the answer. `examples/03-in-production/multi_agent.py` records a timed-out worker as `Missing: B` rather than quietly reporting two sources as if they were three.

This is the same rule as chapter 20's citations, applied between agents instead of between a model and a document.

## Bound the fan-out

A lead that decides how many workers to spawn can spawn forty. Three limits keep it sane:

- **A worker budget per run**, checked before each spawn, the way chapter 26's spend ceiling is checked before each paid call. In the example, a budget of 2 against 3 documents leaves the third document as a declared gap.
- **A step limit per worker**, so one worker cannot loop forever inside a run that looks healthy from outside.
- **A shared clock.** Fan-out is the point of parallelism, so wall-clock time is set by the slowest worker. If the slow one has no timeout, it sets your latency.

## When one agent is better

Choose the single loop when any of these is true:

- One document, one tool call, or one question with a short answer.
- The pieces depend on each other, so a worker's output is the next worker's input. That is a pipeline or a loop, not a fan-out.
- The answer needs one voice. Three workers writing three sections produce three styles.
- You have not measured the single-agent version. Splitting before you have a baseline is how a cheap correct system becomes an expensive correct one.

And when you do split, the trace is what keeps it debuggable: one child span per worker under the lead (chapter 22), so the slow worker and the empty result are visible instead of averaged into a total.

## Try it

`examples/03-in-production/multi_agent.py` runs offline over three short policy documents. The lead plans one question per document, three workers return claims with quotes and sources, the merge removes duplicates while keeping both sources for an agreed value, and the verifier reports `refund_window: 14 days (B); 30 days (A, C)` as a disagreement instead of picking one. It also runs the single-agent baseline for comparison, a worker that times out, and a budget too small to finish.

## Check yourself

1. Give one task where a supervisor beats a single loop and one where it does not, and say what differs between them.
2. Why should the lead merge claims with sources instead of merging the workers' prose summaries?
3. A worker returns an empty artifact. What should the lead put in the final answer?

## Sources (checked 19 December 2026)

- Anthropic, "How we built our multi-agent research system": agents at about 4 times chat token usage, multi-agent at about 15 times, token usage among three factors explaining 95 percent of performance variance on BrowseComp, subagents with their own context windows, effort scaled to query complexity (anthropic.com/engineering/multi-agent-research-system)
- Tracing across agents: chapter 22 of this guide
