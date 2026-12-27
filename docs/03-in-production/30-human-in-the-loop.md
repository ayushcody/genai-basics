# 30. Human in the loop: approvals, interrupts and review queues

Chapter 12 put a policy check in front of every tool call and chapter 26 showed a run that parks at an approval and resumes when a decision arrives. This chapter is about the person on the other end: what they are shown, what their yes is bound to, and why a system that asks too often ends up with approvals that mean nothing.

## An approval is a capability, not a message

The word "approval" hides the engineering. A usable approval has four properties, and losing any one of them turns the gate into a rubber stamp:

- **Bound to the exact arguments.** The token records a hash of the action and its arguments. Changing the recipient, the amount, or the path invalidates it. Without this, "send the summary to my team" becomes a token that sends anything anywhere.
- **Single use.** Executing consumes it. A retry after a crash needs a new decision, or an idempotency key (chapter 26).
- **Expiring.** A yes from Tuesday is not a yes for Friday's batch. Deadlines also protect the queue from filling with stale questions.
- **Failing closed.** No answer is a no. A gate that defaults to "proceed" when the approver is asleep is not a gate.

`examples/03-in-production/approval_gate.py` implements all four in about a hundred lines: tokens bound to an argument digest, an expiry, a single execution, and a pending state that refuses to run.

## What the approver has to see

A prompt that says "the agent wants to run `charge`" is unanswerable. The request should carry, in the approver's language:

- **The action and its exact arguments.** `Charge 120 USD to acct_1`, not "process a payment".
- **The effect**, in business terms: who gets the money, who gets the email, what gets deleted.
- **The cost**, if the action spends money or credits.
- **The undo path**, or the words "not reversible". This is often the deciding fact.
- **What the agent was asked to do.** A person cannot judge whether a step is right without the goal it serves.

Show a diff where you can. A one-line change to a config file is approved in two seconds; a paragraph describing the change is not.

## Risk tiers, so the queue stays short

Approval fatigue is the failure mode that kills these systems. A queue of forty questions a day gets answered the way people answer cookie banners. The fix is to ask less, and to ask better:

| Tier | Examples | Treatment |
| --- | --- | --- |
| Low | reads, drafts, searches, dry runs | run it, log it, no prompt |
| Medium | sending mail to known contacts, small charges within a limit | one approval, batched by target |
| High | money above a limit, deletions, anything new or irreversible | named approver, one action per prompt |

Two rules make the tiers honest. The default for an action you did not classify is high, not low, because the unknown case is exactly where the damage is. And the limit lives in configuration with a named owner, not in a prompt.

Batching is the main lever on attention: three emails to the same customer domain become one question listing all three, answered once. The tokens stay separate, so approving the group still does not let message two execute with message one's arguments. `examples/03-in-production/approval_gate.py` shows both the batch and the refusal.

## Measure the gate, not just the agent

Two numbers tell you whether the loop is working:

- **How often an approval was later undone.** If it is near zero, people are approving without reading, and you should automate more of that tier rather than celebrate.
- **How long a request waits.** A gate that adds twenty minutes to a routine task will be routed around within a week.

Add a third when the stakes are real: the share of approvals that came from the same person in a row. One person approving everything is a single point of failure wearing a control's clothing.

## Where the decision lives

The approval is data, not a blocking call. Chapter 26's pattern applies: park the run with the request written to the journal, exit the process, and let the decision arrive as a signal that is journaled too. Three consequences follow:

- A restart does not lose the pending question, and a replay does not ask it again.
- The run can wait days without holding a worker.
- The decision is auditable: who approved what, when, with which arguments, and what the run did next.

If you are using a framework with an interrupt primitive, this is what it is for. Check that the resume path records the decision, not just the fact of resuming.

## Test the gate

The gate is code, so it gets tests like any other code. The four that matter are the four properties: a widened argument is refused, a second execution is refused, an expired approval is refused, and a low-risk action does not queue at all. `examples/test_examples.py` covers exactly those, plus the batch case where one answer approves three tokens and each still guards its own arguments.

## Try it

`examples/03-in-production/approval_gate.py` runs offline. A file read runs with no prompt; a 120 USD charge waits for one answer and then executes once; an approved email is refused when the recipient changes; a 5,000 USD charge that nobody answers expires and is denied; and three emails to the same domain collapse into one prompt with three separate tokens.

## Check yourself

1. Name the four properties of an approval that holds, and what breaks without each.
2. Why is "unknown action" classified high risk instead of low?
3. Your approval queue has 200 entries a day and an undo rate of 1 percent. What is actually wrong, and what would you change first?

## Sources (checked 19 December 2026)

- This chapter is engineering practice rather than a summary of a specification. The related chapters are 12 (policy checks before tools run), 22 (tracing a run) and 26 (parking a run and resuming it on a signal).
