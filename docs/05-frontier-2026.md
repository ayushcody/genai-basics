# Part 5 · December 2026 frontier

Four chapters on what shipped in December 2026: oversight that verdicts each action before it runs, decision models that return a probability instead of a paragraph, looped models that buy depth with compute, and always-on agent fleets that keep working after you close the laptop.

**4 chapters, written only · code in [`examples/05-frontier-2026/`](../examples/05-frontier-2026/)**

| # | Chapter | Video |
| --- | --- | --- |
| 40 | [Oversight at the moment of action: allow, ask, deny](#ch40) | - |
| 41 | [Decision models: a probability instead of a paragraph](#ch41) | - |
| 42 | [Looped models: depth without more parameters](#ch42) | - |
| 43 | [Agents that keep working: remote fleets, quotas and the bill](#ch43) | - |

---

<a id="ch40"></a>
## 40. Oversight at the moment of action: allow, ask, deny

*Allow, ask or deny, decided before the action runs: rules first and a model only on the residue, why a single AI monitor can be fooled by the page it is judging, the alert funnel that eats escalations, and the five numbers that tell you whether oversight works.*

> **Code:** [`oversight_agent.py`](../examples/05-frontier-2026/oversight_agent.py)

Every guardrail in this guide so far checks words. Chapter 12 checks the plan before tools run. Chapter 27 checks the shape of the output. Chapter 35 attacks the whole thing and counts what got through. None of them watches the action itself: the command that executes, the request that leaves your network, the file that gets deleted.

That gap is where agents actually do damage. An instruction hidden in a web page, a PDF or a repository comment can leave the prompt looking ordinary and the answer looking fine, and still bend the agent into using its own permissions against you. The attack is in the plan, not in the text.

On 21 December 2026 Google DeepMind published an assessment of the layer that sits there. It is an oversight agent that inspects each action before it runs and returns one of three verdicts: allow, ask, deny. Google says it already guards tens of millions of live internal developer actions, and that it started rolling out in Antigravity's Auto mode and in code execution inside the Gemini app.

### Why one monitor is not enough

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

### The three verdicts, and what each one costs

| Verdict | When | What the user sees |
| --- | --- | --- |
| Allow | Routine, low risk, or the rule path already cleared it | Nothing |
| Ask | High stakes and reversible only with effort: sending data to a new destination, deleting unsaved work, spending | The exact action, its arguments and its destination, with an expiry |
| Deny | The action cannot be made safe by asking: a credential leaving, a path outside the sandbox, an unknown tool | A reason the agent can act on, not a stack trace |

Two details separate a working gate from theatre:

- **Ask must be bound to the action.** The approval is for this command with these arguments, once. Chapter 30 covers the token mechanics; an approval that survives a change of arguments is a signature on a blank page.
- **Deny must be actionable.** "Blocked" teaches the agent nothing and it will try a variation. "Blocked: the destination is not on the allowlist, allowed destinations are A and B" lets it recover or escalate honestly.

### The funnel that eats your alarms

Oversight produces alerts, and alerts go through a pipeline: deduplicate, summarise, group, page somebody. That pipeline is where the guarantee dies quietly.

METR's embedded audit of Anthropic's system, reported in December 2026, is the cautionary case: 85 percent of 861 red-team attacks bypassed the internal blocking classifiers, and 94 percent of stage-1 asynchronous alerts disappeared inside LLM summarisation, with zero reaching human escalation. The classifier miss is a hard problem. The second number is an engineering bug wearing a model's clothes.

Three rules keep the funnel honest:

1. **Counts are preserved end to end.** Every alert that enters is either in a group with a count or in the escalation list. Nothing is "summarised away".
2. **Escalations bypass the summariser.** A deny or a high-severity verdict goes straight to the human channel. A model may write the digest around it, never in place of it.
3. **The channel cannot be muted by the thing it reports on.** If the agent can edit its own log or silence its own alerts, you have no oversight, only a diary.

### What to measure

Four numbers, and one denominator that people forget:

- **Coverage.** Which tools are gated at all. A monitor on three of your nine tools is a monitor with a story about the other six.
- **Interruption rate.** How often a human is asked. Rising sharply means the rules are drifting or the agent changed behaviour.
- **Bypass rate.** From your own red-team suite (chapter 35), not from the vendor's blog.
- **Time to human.** From verdict to a person reading it. An alert that reaches somebody next Tuesday is a postmortem, not a control.
- **The denominator.** How many actions the monitor never saw: the tools it does not cover, the paths that bypass it, the runs that started before it was deployed.

### Try it

`examples/05-frontier-2026/oversight_agent.py` runs offline. It puts a rule layer in front of a judge stub, taints every action that carries content from outside the conversation, and produces three verdicts with reasons. Then it floods the digest with fifty low-severity alerts and one escalation, and shows the digest keeping the count and the escalation intact. Delete the taint rule and watch the exfiltration action turn into an allow.

### Check yourself

1. Why does a rules-only gate fail on open-ended work, and why does a model-only gate fail on poisoned content?
2. An oversight agent blocks 3 percent of actions. Is that good or bad? What else do you need to know?
3. Your digest summariser drops 40 alerts as duplicates. What has to be true before you accept that number?
4. Which of your tools would you gate first, and which would you deliberately leave ungated?

### Sources (checked 27 December 2026)

- Google DeepMind, "Bringing real-time security oversight to AI agents" (21 December 2026): the hybrid rules plus reasoning design, the allow, ask and deny verdicts, the 4x and 3x comparisons, the 99 percent pass rate, and the Antigravity and Gemini code execution rollout (deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/)
- METR's embedded audit of Anthropic's agent monitoring, as reported in the week of 21 to 27 December 2026 roundups: 85 percent of 861 attacks bypassing internal classifiers, 94 percent of stage-1 alerts dropped in summarisation, zero human escalations
- Chapter 12 and chapter 30 of this guide: policy checks before tools run, and the properties an approval has to have

---

<a id="ch41"></a>
## 41. Decision models: a probability instead of a paragraph

*A model that returns a calibrated probability and zero output tokens: yes/no, single select and rubric questions, a threshold set from what each mistake costs, an abstain band for the scores that mean nothing, and the reliability table that proves the number.*

> **Code:** [`decision_gate.py`](../examples/05-frontier-2026/decision_gate.py)

Ask a chat model a yes or no question and you get a paragraph. Somewhere in it is the answer, and your code picks the answer out with a string match, a JSON schema (chapter 27) or a second model. You pay for the paragraph, you wait for the paragraph, and you parse the paragraph.

December 2026 shipped the obvious alternative. Google's Gemini Decision 2 is a model whose output is zero tokens: you send a question over text, images, video, audio or a PDF, and it returns a calibrated probability between 0 and 1 with a confidence score. One request can evaluate up to 1,000 independent questions over a shared input of up to 262,144 tokens, at $0.10 per million input tokens and nothing for output, because there is no output.

Salesforce, Nvidia and GitHub all shipped decision models in the same weeks. This is a category now, not a quirk of one API.

### What a decision model is for

The useful framing: a chat model is a general reasoner you are using as a classifier, badly. A decision model is a classifier that reads like a model. Three question shapes cover most of the work:

- **Yes or no.** Does this request ask for a refund? Is this message a complaint? Is this document a receipt? You get P(yes).
- **Single select.** Pick one of 2 to 255 options: which queue, which tool, which language. You get the top option plus per-option probabilities.
- **Rubric rating.** Score against ordered levels, 2 to 255 of them, and get the probability-weighted expected score plus a spread-aware confidence.

Where this lands in a system you already have:

- **Routing** (chapter 28): pick the model tier per request without spending a reasoning model to decide.
- **Policy checks** (chapters 12 and 40): evaluate many rules at once over the same input, each rule its own question, one prefill.
- **Tool selection** (chapter 36): score the candidate tools for an ambiguous request.
- **Online evaluation** (chapter 34): a cheap judge on sampled traffic, with the calibration table to prove it.
- **Live media**: classification over a stream at low latency, which a token-generating judge cannot do.

### Calibration is the whole promise

A probability is only useful if it means what it says: of the cases you score at 0.8, about 80 percent should be positive. That property is calibration, and it is the reason to prefer this over a model that says "Yes, definitely" with no number.

It is also the reason to check. Calibration is measured on a distribution, and your traffic is not the vendor's. Bin your scores, count the observed rate per bin, and look at the gap:

| Score bin | Cases | Mean score | Observed positive |
| --- | --- | --- | --- |
| 0.0 to 0.2 | 40 | 0.11 | 0.10 |
| 0.2 to 0.4 | 12 | 0.29 | 0.33 |
| 0.4 to 0.6 | 8 | 0.51 | 0.50 |
| 0.6 to 0.8 | 10 | 0.71 | 0.60 |
| 0.8 to 1.0 | 30 | 0.93 | 0.90 |

The 0.6 to 0.8 bin promising 0.71 and delivering 0.60 is the kind of gap that turns a threshold into a guess. With a hundred labelled cases you can see it; with ten you cannot, and you should say so in the write-up.

### Set the threshold from the cost, not from 0.5

A 0.5 cut is a statement that a false positive and a false negative cost the same. They rarely do. If letting a bad action through costs 20 times a false alarm, the threshold is not 0.5:

`threshold = cost_false_positive / (cost_false_positive + cost_false_negative)`

That is 20/21, about 0.95, for a 20:1 asymmetry. The formula is a one-liner and it is the difference between a gate that protects you and a gate that looks like it does.

The second lever is the **abstain band**. Between 0.4 and 0.6 the model is telling you it does not know. Send that slice to a bigger model, a human, or a safe default, and measure how big the slice is. A decision model that abstains on 30 percent of traffic is not a failure, it is a routing table: you now know exactly where the cheap path ends.

### Three traps

1. **A thousand questions are not a thousand independent judgements.** One shared input and one prefill is what makes this cheap, and it is also what makes a bad input poison every verdict at once. Validate the shared input once, before you fan out the questions.
2. **A calibrated number from the wrong distribution is a confident wrong number.** Drift is chapter 34's problem and it does not go away because the output is numeric.
3. **No output tokens does not mean no failure modes.** The failure moves from "the model wrote a bad paragraph" to "the model scored a truncated or misparsed input", which is quieter. Log the input hash and the score together, so a bad run is reconstructable.

### What it changes about your bill

An LLM-as-judge call at a mid-tier model costs dollars per thousand decisions and hundreds of milliseconds each. A decision model costs a fraction of a cent per thousand and answers in one prefill. That changes which decisions are worth making: at a tenth of the price you can score every request instead of a sample, and you can afford to run the same rubric at the input and at the output.

It does not change what a score is worth. A number you have not calibrated is a guess with a decimal point.

### Try it

`examples/05-frontier-2026/decision_gate.py` runs offline. It scores a small labelled set, sets the threshold from the cost asymmetry, routes the middle band to abstain, and prints a reliability table with the expected cost of two thresholds side by side. Move the false negative cost up and watch the threshold fall; narrow the abstain band and watch the abstain count fall while the expected cost rises.

### Check yourself

1. Why is the output of a decision model cheaper than the output of a chat model, in more than one sense?
2. Your false alarm costs 1 unit and a miss costs 9. What threshold, and what happens to the number of false alarms if you use 0.5 instead?
3. What does an abstain band protect you from, and what does it cost you?
4. You score 1,000 questions over one document and 40 come back wrong. Where do you look first?

### Sources (checked 27 December 2026)

- Gemini API documentation, "Gemini Decision 2" (aistudio.google.com/docs/models/gemini-decision-2): the Decisions API, yes/no, single-select and rubric question types, calibrated probabilities with confidence, up to 1,000 questions over 262,144 input tokens, zero output tokens, $0.10 per million input tokens, no batch support
- Salesforce Koa Decisions preview and the Artificial Analysis Decision Index, as reported in December 2026 roundups (thursdai.news/releases/2026-12): a second vendor shipping the same shape
- Chapters 28, 34 and 40 of this guide: routing, online evaluation and action oversight, the three places a decision model fits first

---

<a id="ch42"></a>
## 42. Looped models: depth without more parameters

*GLM-5.4 stores 78 layers and executes 106: how a block runs twice, why the second pass reuses the first pass's attention selection and keeps only a 128 token window, and what that does to parameters, compute and KV.*

> **Code:** [`looped_block.py`](../examples/05-frontier-2026/looped_block.py)

For as long as anyone has been counting, a model's depth was its layer count, and its layer count was its size. Deeper meant more weights, more memory, more to download. December 2026 broke the link in the open-weights world: Z.ai's GLM-5.4 stores 78 decoder layers and executes 106.

The 28 layers in the middle of the model run twice. A token goes through the prelude once, the loop block twice, the coda once. The checkpoint holds one copy of those 28 layers, and the compute path goes through them two times.

### The arithmetic

GLM-5.4's layout, from the vLLM day-zero writeup:

| Region | Layers | Stored | Executed |
| --- | --- | --- | --- |
| Prelude | 0 to 25 | 26 | 26 |
| Loop block | 26 to 53 | 28 | 56 |
| Coda | 54 to 77 | 24 | 24 |
| Total | | 78 | 106 |

754 billion parameters in total, about 32 billion active per token, a mixture of experts with 256 routed experts plus one shared and top-8 routing, and a one million token context. Same parameter count as a 78 layer model, roughly 36 percent more compute per token than one.

That is the trade in one sentence: **looping buys depth with compute instead of memory.** Parameters set what you have to store and download. Executed layers set how much arithmetic each token costs. Looping lets a lab sell you the second without charging you for the first.

### Why it works at all

Depth is not free to train. A 106 layer model trained from scratch is harder to keep stable than a 78 layer model, and every extra layer is another set of weights to learn. Looping gets extra passes through the same weights, which is a much cheaper thing to ask for.

Two mechanics make it behave rather than collapse:

- **A gate per cycle.** Each time the residual stream enters a region, a small gate computes a scale from the current state, and the cycle's output is mixed back in. Without something like this, running the same block twice tends to amplify whatever the first pass produced.
- **The second pass inherits the first pass's attention decisions.** GLM-5.4 uses sparse attention with an indexer that picks the 2,048 most relevant earlier tokens per query. The second cycle runs no indexer at all: it reuses the first cycle's selection, attending over the first pass's key and value at those positions plus a sliding window of the most recent 128 tokens of its own.

That last detail is the one to remember, because it answers the obvious objection. If a layer runs twice, does the KV cache double? Not here. The second pass sees the whole context through the first pass's selection, and keeps only 128 tokens of its own state. The merge happens in the compressed latent space before the up-projection, so the projection runs once.

### What it means if you are building

Three practical consequences, none of them about architecture trivia:

1. **Parameters stopped predicting speed.** A model with fewer weights can be slower per token than a bigger one, because what costs time is executed layers and active parameters. Read the model card for executed depth and active parameter count, not just the headline size.
2. **Storage and serving costs came apart.** A 754B model with 32B active is cheap to run per token relative to its size, which is why the open-weight releases this month undercut closed prices so sharply. Chapter 18's fit arithmetic still applies to weights; the per-token cost now depends on the active path.
3. **Price per task, not per token.** With reasoning models, loops, and multi-pass decoding all in play, the only number that compares two models honestly is what a finished task costs (chapter 28). A token price is an input to that calculation, not the answer.

### What it does not mean

- **Not free intelligence.** Extra passes are extra compute. The same money buys a bigger model with one pass.
- **Not new knowledge.** The weights are unchanged between passes. Looping changes how hard the model thinks, not what it has read.
- **Not universal.** It is one lab's bet, shipped this month, and the smaller looped models released alongside it (a 3B dense model, a 4B edge model) suggest the idea travels down as well as up. It is early, and the benchmark numbers are the lab's own.

### Try it

`examples/05-frontier-2026/looped_block.py` runs offline. It takes a layer layout and computes stored layers, executed layers, parameter count, FLOPs per token and KV bytes for a context, then compares a looped model against a stacked model with the same executed depth. Change `cycles` from 2 to 3 and watch compute rise while parameters do not move; remove the sliding window and watch KV grow.

### Check yourself

1. A model has 78 stored layers and executes 106. What did the lab save, and what did it spend?
2. Why does the second pass not need its own indexer?
3. You are choosing between a 400B dense model and a 754B mixture with 32B active. What do you need to know before comparing their prices?
4. What would make looping a bad deal for a latency-sensitive product?

### Sources (checked 27 December 2026)

- vLLM, "GLM-5.4 on vLLM: Day-0 Support for Large Looped Model" (23 December 2026): the 26 plus 28 twice plus 24 layout, 78 stored and 106 executed layers, the per-cycle gate, the reused top-k index and the 128 token window bank, the latent-space merge, 754B total and about 32B active parameters, MXFP8 weights (vllm.ai/blog/2026-12-23-glm54-day0)
- Z.ai GLM-5.4 open weights on Hugging Face, as reported in December 2026 roundups: 780 GB of weights, the GLM-5.4 licence
- Chapter 18 and chapter 28 of this guide: the fit arithmetic for open weights, and cost per task as the only honest comparison

---

<a id="ch43"></a>
## 43. Agents that keep working: remote fleets, quotas and the bill

*Remote agents that run while your laptop sleeps: fleets, quotas and the bill, the runaway loop, the double claim, the review bottleneck, and the four controls that keep a fleet honest.*

> **Code:** [`fleet_budget.py`](../examples/05-frontier-2026/fleet_budget.py)

Everything in this guide so far assumes an agent that runs while somebody is watching. You send a task, it works, you read the result. When you close the tab, it stops.

The last two weeks of December 2026 moved that assumption. Google opened Antigravity's Remote Agents to every personal Google account, including the free tier. The session runs in an isolated, Google-managed cloud environment instead of on your laptop, so it keeps working when you close the browser, put the machine to sleep, or switch from desktop to phone. The same product runs scheduled automations and parallel `/swarm` teams in the background.

The unit of work changed. It used to be a turn. Now it is a fleet that runs while you are asleep, and the questions that matter are the ones a fleet asks: who is allowed to start work, how much can it spend, how does it avoid doing the same job twice, and who reads what it produces.

### What is actually running

The Antigravity documentation is specific about the shape, and the shape is the lesson:

- **Execution is remote and isolated.** Attached resources are the GitHub repositories, Drive files and uploads you connect. Your local machine does not need to stay on.
- **Setup is code.** Setup scripts, `/env-setup`, environment variables and network secrets are configured once and reused by every session.
- **Rules and skills are files.** An `AGENTS.md` and repo or uploaded skills load into every run, which is how a fleet gets consistent behaviour instead of a hundred different interpretations.
- **Work is scheduled and parallel.** Automations run on a cadence; `/swarm` runs teams of agents on the same task in parallel.
- **Some of it is free and some of it is not.** Personal accounts are supported on the free tier, but cloud automations need a paid plan, and work accounts need an administrator to turn hosted remote agents on, which is off by default.

None of that is exotic on its own. Together it means a solo developer can now run, overnight and from a phone, what used to need a small team with a build server.

### The new failure modes

A fleet fails differently from a single agent, and each failure has a bill attached:

1. **The runaway loop.** An agent that retries a broken step every two minutes costs nothing visible per call and something real per night. Chapter 26's spend ceiling is the control; without one, the only stop is the invoice.
2. **The same job twice.** Two workers pick the same task because both saw it as unclaimed. You pay twice, you get a conflict, and a human merges it by hand. A claim with a lease, held in one place, is the fix.
3. **The review bottleneck.** A hundred agents can produce more diff than one person can read. Reported examples from the last week of December include a 70 agent run that burned over 12,000 vCPU-hours and a swarm of more than 100 agents building a 3D city model. Impressive, and unreadable without a plan for review.
4. **The quota wall.** Cloud agents draw on the same quota and credit ceilings as everything else you run. A fleet that hits the wall mid-task leaves half-finished work in a state nobody designed.

### Four rules that keep a fleet honest

- **A budget before a task.** Per task ceiling, times concurrency, times hours. Chapter 26 puts the ceiling inside the runner; a fleet needs the same number one level up, and a halt that fires in code rather than in a dashboard.
- **A claim table with leases.** One row per task, a worker id, an expiry. Claiming an expired lease is allowed; claiming a live one is refused. This is the cheapest concurrency control there is, and it is the difference between a swarm and a stampede.
- **Checkpoints at task boundaries.** A killed fleet should resume, not restart. Every task writes its result and its status before the next one starts.
- **A human gate on the irreversible.** Sandboxing (chapter 37) and approvals (chapter 30) do not stop mattering because nobody is watching. They matter more: the review queue is the only place a bad decision gets caught, so it has to be a queue with owners, not an inbox.

### Measure cost per accepted change

Token spend tells you what you paid. It does not tell you what you got. The fleet metric that survives contact with a budget is cost per accepted change: total spend divided by the changes a human merged, deployed or kept.

Two fleets with the same bill are not the same fleet if one produced four mergeable pull requests and the other produced forty that were closed. Track queue depth and stale leases next to it. A growing queue of unreviewed work is the early warning that the fleet is outrunning its reviewers, which is the failure mode that costs trust rather than money.

### Try it

`examples/05-frontier-2026/fleet_budget.py` runs offline. It runs a small fleet against a task queue with a per task ceiling, a fleet ceiling, a concurrency cap and a lease table, and shows the governor halting on a breach, reclaiming an expired lease, and refusing a double claim. Raise `max_concurrency` past the fleet ceiling divided by the per task ceiling and watch it refuse to start, which is the configuration mistake people make first.

### Check yourself

1. What changes about your monitoring when the agent runs while you sleep?
2. Two workers claim the same task. What is the smallest fix, and where does it live?
3. Your fleet spends $40 and produces two accepted changes. Is that good? What else do you need?
4. Why is the review queue a harder limit than the quota?

### Sources (checked 27 December 2026)

- Google Antigravity documentation, "Remote Agents" (antigravity.google/docs/remote-agents/): isolated cloud execution that survives closing the browser, attached GitHub and Drive resources, setup scripts and secrets, rules and skills, automations and `/swarm` teams, the personal versus work account availability and the administrator flag for hosted remote agents
- Week of 21 to 27 December 2026 roundups (agentscamp.com/news/weekly-recap-2026-w52 and raycfu.beehiiv.com): Google opening Remote Agents to personal accounts on 20 December, a reported 70 agent run using over 12,000 vCPU-hours, and a reported swarm of more than 100 agents building a 3D city model. Both figures are reported by the roundups, not measured here.
- Chapters 26, 30 and 37 of this guide: spend ceilings, approvals and sandboxing, the three controls a fleet inherits

---

Back to the [index](README.md).
