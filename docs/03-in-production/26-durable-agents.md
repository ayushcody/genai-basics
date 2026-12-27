# 26. Agents that survive a crash

Chapter 22 gave you the trace, which tells you after the fact where a run broke. This chapter is about the run that breaks and has to continue. An agent run is a program that can last minutes or days, and the process holding it will die: a deploy, an out-of-memory kill, a laptop lid. Everything in memory goes with it. If the state lived only there, the work is gone, and worse, the user cannot tell whether the refund went through.

## The journal is the state

Treat a run as an ordered list of **steps**, and treat an append-only **journal** as the source of truth about them. Each step gets two rows: one written before the effect, one after it.

```
s3  started
s3  done   {"charged": 20.0}
```

Writing the intent first is the whole trick. A crash leaves the step in `started`, which means "unknown, go and check" rather than "never happened". A run that assumes the second is how you charge twice.

This is what durable execution engines formalise. Temporal records every step in an Event History, and on a crash another worker **replays** the history to rebuild the state, including local variables. Completed steps do not run again; their recorded results are reused.

## Checkpoints, and the determinism they need

A checkpoint is the run's state after a step: the plan cursor, variables, budget spent, decisions taken. Resuming means loading the checkpoint, replaying the journal, and continuing at the first step that is not `done`.

Replay only works if the code is deterministic between steps. Anything the run reads from outside itself has to be recorded:

- the clock, read from the recorded value rather than `now()`
- randomness and ids
- model responses (record the output; do not call the model again on replay, which is also cheaper, chapter 23)
- timer fire times

Temporal's answer is a set of replay-safe APIs, and the reason it needs them is the same reason you need this: `Date.now()` returns something different on replay and the branch it took disappears.

## Exactly-once effects need idempotency

Replay is free for pure steps and dangerous for anything with a side effect. Two layers:

1. **The journal skips steps already `done`.** This handles the ordinary crash.
2. **The effect carries an idempotency key.** This handles the nasty one: the crash lands after the charge and before the journal write. On resume the step is `started`, so you retry it, and the key makes the retry return the first result instead of charging again.

Stripe's version of this is worth reading for the details: the key is client-generated, the first response is stored and replayed for retries with the same key, keys expire after at least 24 hours, and reusing a key with different parameters is an error rather than a silent second charge. Temporal says the same thing about activities in one line: they should be idempotent so retries can be processed without duplicate side effects.

Derive the key from the run and the step (`run-1:s3`), never from a random value generated at call time, or the retry gets a new key and you have built nothing.

## Long waits are timers, not sleeps

A run waiting for an approval, a shipment, or a cooldown must not hold a process. Park it: journal a timer with a due time, exit, and let a scheduler resume. Temporal records timers as events, so a replay does not wait again, it reads that the timer already fired.

Approvals follow the same shape with a human in the loop. The run parks at the approval step; the decision arrives as a **signal** and is journaled as data; the run resumes from that step with the decision in hand. Journal the decision itself, not just the fact of resuming: a replay that has to ask again is a run that can be approved twice.

## A spend ceiling per run

An agent that loops on a paid API is an invoice with a bug attached. Keep a per-run budget that is checked *before* each call, not after:

- count spend as each step completes, and persist it with the checkpoint
- refuse the call that would exceed the ceiling, and end the run in a clear terminal state
- cap steps and wall-clock time the same way, because a cheap step in a tight loop is still unbounded

A ceiling that only warns is not a ceiling. The run needs a state that says "stopped by budget", so nobody resumes it accidentally.

## When the journal itself is broken

Distinguish two cases:

- **A torn last line.** The process died mid-write. Drop the incomplete row, keep the `started` row before it, and resume by checking that step. This is recoverable.
- **A checksum mismatch anywhere else, or a row that does not parse.** The journal is not trustworthy. Fail loudly and stop. Silently restarting from zero repeats every effect the run already made.

That is the rule that keeps this chapter honest: a corrupted journal is an incident, not a retry.

## Try it

`examples/03-in-production/durable_run.py` runs offline. It is a small journal-backed runner over seven scripted steps with a checksummed journal, an idempotency-keyed payment ledger, a spend ceiling and a parkable approval. The demo crashes after step 2 and resumes with steps 1 and 2 skipped; crashes between the charge and the journal write and shows the retry absorbed by the key; halts at the sixth call under a 5.0 ceiling; resumes a parked approval with its decision journaled; and refuses a tampered journal instead of starting over.

## Check yourself

1. Why write `started` before the effect instead of only writing `done` after it?
2. The crash lands after the charge and before the journal write. What stops the second charge, and what would happen without it?
3. Your journal has one unparsable row in the middle. What do you do, and why is restarting the wrong answer?

## Sources (checked 15 December 2026)

- Temporal, "What is Durable Execution?": Event History, replay to rebuild state, completed steps not re-run, state kept across failures (docs.temporal.io/encyclopedia/durable-execution)
- Temporal, "Temporal Workflow": replay of Event History step by step, timers recorded as events, replay-safe time and randomness, activities not executed again during replay (docs.temporal.io/workflows)
- Temporal, "What is a Temporal Activity?": activities should be idempotent so retries do not duplicate side effects (docs.temporal.io/activities)
- Stripe, "Idempotent requests": client-generated keys, stored response replayed on retry, parameter comparison, 24-hour key retention (docs.stripe.com/api/idempotent_requests)
- Recording model output instead of re-calling on replay: chapter 23 of this guide
