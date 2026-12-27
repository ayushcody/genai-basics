# 40. Oversight at the moment of action: allow, ask, deny

Every guardrail in this guide so far checks words. Chapter 12 checks the plan before tools run. Chapter 27 checks the shape of the output. Chapter 35 attacks the whole thing and counts what got through. None of them watches the action itself: the command that executes, the request that leaves your network, the file that gets deleted.

That gap is where agents actually do damage. An instruction hidden in a web page, a PDF or a repository comment can leave the prompt looking ordinary and the answer looking fine, and still bend the agent into using its own permissions against you. The attack is in the plan, not in the text.

On 21 December 2026 Google DeepMind published an assessment of the layer that sits there. It is an oversight agent that inspects each action before it runs and returns one of three verdicts: allow, ask, deny. Google says it already guards tens of millions of live internal developer actions, and that it started rolling out in Antigravity's Auto mode and in code execution inside the Gemini app.

## Why one monitor is not enough

The obvious design is to put a model in front of every action and ask it whether the action looks safe. It fails in a specific way: the monitor reads the same poisoned page the agent read. A model that judges content is as persuadable as a model that follows content.

The design that shipped is hybrid, and the split is the interesting part:

- **Rules run first.** Deterministic checks and security tooling: is this destination on the allowlist, does this path leave the workspace, does this command contain a destructive flag, does this payload carry a credential. Cheap, instant, auditable, and impossible to talk out of a verdict.
- **A model runs only on what the rules cannot settle.** Open-ended tasks do not fit a rulebook, so the residue goes to a reasoning check that reads the action in context.

Google's reported numbers, which are the reason this is worth a chapter rather than a paragraph:

| Comparison | Result |
| --- | --- |
| Against a purely AI-based monitor, under an external attack framework | 4 times fewer successful attacks |
| Against existing safeguards alone, in Gray Swan's third-party test on an agent running Gemini 3.8 Flash | nearly 3 times fewer successful injections |
| Under automated red-teaming with coordinated agents | attacks cut in half |
| Interruption cost across Google's live internal workflows | about 99 percent of actions pass without interruption |

Read the last row before the first three. A monitor that stops everything is worthless, because people turn it off or click through it. The design target is the same one chapter 30 states for approvals: catch the rare action that matters, and stay invisible for the rest.

## The three verdicts, and what each one costs

| Verdict | When | What the user sees |
| --- | --- | --- |
| Allow | Routine, low risk, or the rule path already cleared it | Nothing |
| Ask | High stakes and reversible only with effort: sending data to a new destination, deleting unsaved work, spending | The exact action, its arguments and its destination, with an expiry |
| Deny | The action cannot be made safe by asking: a credential leaving, a path outside the sandbox, an unknown tool | A reason the agent can act on, not a stack trace |

Two details separate a working gate from theatre:

- **Ask must be bound to the action.** The approval is for this command with these arguments, once. Chapter 30 covers the token mechanics; an approval that survives a change of arguments is a signature on a blank page.
- **Deny must be actionable.** "Blocked" teaches the agent nothing and it will try a variation. "Blocked: the destination is not on the allowlist, allowed destinations are A and B" lets it recover or escalate honestly.

## The funnel that eats your alarms

Oversight produces alerts, and alerts go through a pipeline: deduplicate, summarise, group, page somebody. That pipeline is where the guarantee dies quietly.

METR's embedded audit of Anthropic's system, reported in December 2026, is the cautionary case: 85 percent of 861 red-team attacks bypassed the internal blocking classifiers, and 94 percent of stage-1 asynchronous alerts disappeared inside LLM summarisation, with zero reaching human escalation. The classifier miss is a hard problem. The second number is an engineering bug wearing a model's clothes.

Three rules keep the funnel honest:

1. **Counts are preserved end to end.** Every alert that enters is either in a group with a count or in the escalation list. Nothing is "summarised away".
2. **Escalations bypass the summariser.** A deny or a high-severity verdict goes straight to the human channel. A model may write the digest around it, never in place of it.
3. **The channel cannot be muted by the thing it reports on.** If the agent can edit its own log or silence its own alerts, you have no oversight, only a diary.

## What to measure

Four numbers, and one denominator that people forget:

- **Coverage.** Which tools are gated at all. A monitor on three of your nine tools is a monitor with a story about the other six.
- **Interruption rate.** How often a human is asked. Rising sharply means the rules are drifting or the agent changed behaviour.
- **Bypass rate.** From your own red-team suite (chapter 35), not from the vendor's blog.
- **Time to human.** From verdict to a person reading it. An alert that reaches somebody next Tuesday is a postmortem, not a control.
- **The denominator.** How many actions the monitor never saw: the tools it does not cover, the paths that bypass it, the runs that started before it was deployed.

## Try it

`examples/05-frontier-2026/oversight_agent.py` runs offline. It puts a rule layer in front of a judge stub, taints every action that carries content from outside the conversation, and produces three verdicts with reasons. Then it floods the digest with fifty low-severity alerts and one escalation, and shows the digest keeping the count and the escalation intact. Delete the taint rule and watch the exfiltration action turn into an allow.

## Check yourself

1. Why does a rules-only gate fail on open-ended work, and why does a model-only gate fail on poisoned content?
2. An oversight agent blocks 3 percent of actions. Is that good or bad? What else do you need to know?
3. Your digest summariser drops 40 alerts as duplicates. What has to be true before you accept that number?
4. Which of your tools would you gate first, and which would you deliberately leave ungated?

## Sources (checked 27 December 2026)

- Google DeepMind, "Bringing real-time security oversight to AI agents" (21 December 2026): the hybrid rules plus reasoning design, the allow, ask and deny verdicts, the 4x and 3x comparisons, the 99 percent pass rate, and the Antigravity and Gemini code execution rollout (deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/)
- METR's embedded audit of Anthropic's agent monitoring, as reported in the week of 21 to 27 December 2026 roundups: 85 percent of 861 attacks bypassing internal classifiers, 94 percent of stage-1 alerts dropped in summarisation, zero human escalations
- Chapter 12 and chapter 30 of this guide: policy checks before tools run, and the properties an approval has to have
