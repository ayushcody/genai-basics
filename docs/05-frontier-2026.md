# Part 5 · December 2026 frontier

Eight chapters on what shipped in December 2026: oversight that verdicts each action before it runs, decision models that return a probability instead of a paragraph, looped models that buy depth with compute, always-on agent fleets that keep working after you close the laptop, the thinking bill that arrived when reasoning became the default, full-duplex voice that listens while it speaks, the managed agent runtime, and containment when the model is the threat.

**8 chapters, written only · code in [`examples/05-frontier-2026/`](../examples/05-frontier-2026/)**

| # | Chapter | Video |
| --- | --- | --- |
| 40 | [Oversight at the moment of action: allow, ask, deny](#ch40) | - |
| 41 | [Decision models: a probability instead of a paragraph](#ch41) | - |
| 42 | [Looped models: depth without more parameters](#ch42) | - |
| 43 | [Agents that keep working: remote fleets, quotas and the bill](#ch43) | - |
| 44 | [The thinking bill: output tokens, resumption and a turn budget](#ch44) | - |
| 45 | [Full-duplex voice: listening while speaking](#ch45) | - |
| 46 | [The managed agent runtime: what you hand over and what you keep](#ch46) | - |
| 47 | [Containment: when the model is the threat](#ch47) | - |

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

<a id="ch44"></a>
## 44. The thinking bill: output tokens, resumption and a turn budget

*Thinking is on by default now: why output tokens decide the bill, what resuming a long run charges you again, the effort dial that moves cost per task by six times, and the per-turn ceiling that stops a run before it stops your month.*

> **Code:** [`turn_budget.py`](../examples/05-frontier-2026/turn_budget.py)

List prices barely moved in the last week of December 2026. Anthropic shipped Claude Opus 5.6 at $4 and $20 per million input and output tokens and Sonnet 5.6 at $2 and $10, the same rates as the models they replaced. Moonshot's Kimi K3.2 Flash arrived at $0.30 and $1.20, sixteen times cheaper per output token than Opus.

The bills went up anyway, and the reason is in the shape of the models, not the price list.

On Artificial Analysis, Kimi K3.2 Flash running at its default `max` effort averaged about 277,000 output tokens per task, which priced at its own rates is roughly $1.54 per task. A flagship that writes 40,000 output tokens on the same task, at sixteen times the price per token, comes out cheaper per task. The cheaper model was the more expensive one to run, because a task is measured in tokens written, and thinking is written.

That is the shift this chapter is about. Chapter 8 already warned that the scratchpad is billed as output tokens. In late December the scratchpad stopped being optional.

### Three things changed in the same week

**Thinking became the default, not a setting.** Claude 5.6 has thinking always on. The API returns an error if you disable it, and Claude Code resets a saved effort level to medium. If your code was written against a model where reasoning was opt-in, your cost per call changed without your code changing.

**Output length now varies more between models than price does.** Ling-3.3-flash writes about 195,000 output tokens per test task on Artificial Analysis against about 134,000 for comparable open models, and Ant's own note says it produces up to 2.75 times the output of its predecessor on the same hardware. Same job, same answer quality, larger bill. Comparing two models on dollars per million tokens and not on tokens per task is comparing the wrong two numbers.

**Resuming a long run bills the earlier output again.** Anthropic's Resumable Messages beta, shipped 22 December, keeps a turn alive for 24 hours with 15 to 60 minute timeouts across eight SDKs. The detail that belongs in your budget: on resume, the prior output is re-billed as input tokens. Resume a five-turn run at turn four and you pay again for everything the model already wrote.

### The arithmetic, with one task

Take one task, five turns, with the input growing as the context fills, and run it at three effort settings on the same model at $0.30 and $1.20:

| Effort | Output tokens | Cost per task | Accepted | Cost per accepted task |
| --- | --- | --- | --- | --- |
| low | 18,000 | $0.077 | 62% | $0.124 |
| medium | 48,000 | $0.113 | 78% | $0.145 |
| max | 277,000 | $0.388 | 84% | $0.461 |

The numbers are illustrative and the acceptance rates are invented, but the shape is the point. Maximum effort buys six points of acceptance for three times the cost per accepted task. Medium effort is the cheapest thing that works, and low effort looks cheap per task and is only marginally cheaper per task that actually landed.

Two rules fall out of that table:

- **Cost per accepted task is the number to compare**, not cost per task and certainly not cost per million tokens. A model that answers 60 percent of the time is not cheaper than one that answers 80 percent of the time unless it is more than a third cheaper per attempt.
- **The effort dial is a bigger lever than the vendor.** Sixteen times on the price list is roughly cancelled by five times on output length, and both are smaller than what the effort setting does inside one model.

### A cap, and what it costs

A per-turn output ceiling is the cheapest control there is: refuse a turn that would write more than N tokens and make it try again with the answer only. It is not free. The retry carries the capped output back as input, and a capped turn is a truncated turn, so some fraction of answers will now be wrong for a new reason.

In the example that ships with this chapter, capping the fourth turn of the max run at 20,000 tokens costs less than letting it run, and produces a retry that has to be paid for and checked. A cap is a trade you make with numbers: how much output do your good answers actually need, measured on your own eval set (chapter 5), not on the model's reputation.

### Resumption is a new billed event

Resuming the five-turn max run at turn four re-bills 221,600 tokens of earlier output as input. At $0.30 per million input tokens that is small change. At a flagship's $4 it is nearly a dollar before the resumed turn has written anything, which on a small task is more than the original run.

So treat a resume as a new cost event with its own line in the log, not as a continuation. Three things make it survivable:

- **Resume late, not often.** Checkpoint at task boundaries and resume once, rather than resuming after every retry (chapter 26 has the checkpoint discipline).
- **Bound the resumable window.** A 24-hour session with a long output history is a bill waiting for a failure to happen. Close sessions you are not going to continue.
- **Put the resume cost in the same ledger as the turns**, so a task's total includes the second attempt.

### Three controls, in code

1. **Pin effort below the maximum** for anything that runs unattended, and raise it only for the steps your eval set says need it. A default set by the vendor is a default set for the vendor's benchmark, not your workload.
2. **Cap output per turn and cost per task before the call**, not in a dashboard after it. The `TurnBudget` in the example refuses a turn that would cross either ceiling and stops the task with a reason.
3. **Log tokens per turn, then read the log per task.** One turn eating 80 percent of a task's tokens is invisible in a monthly total and obvious in a per-turn log.

None of this is new accounting. It is the same argument as chapter 23's caching and chapter 28's routing, applied to the token that grew: the one the model writes to itself.

### Try it

`examples/05-frontier-2026/turn_budget.py` runs offline. It prices one task at three effort settings, prints cost per accepted task beside cost per task, caps a turn and prices the retry, resumes a run and shows the re-billed tokens, and then runs a `TurnBudget` that halts on the first ceiling it crosses. Change the acceptance rates and watch which effort level wins; raise the per-turn cap and watch the truncation disappear and the bill grow.

### Check yourself

1. A model is 16 times cheaper per output token and writes five times as much. Which is cheaper per task, and what else do you need to know?
2. Your resume re-bills prior output as input. Why is that worse on a flagship than on a budget model, in relative terms?
3. What does a per-turn output cap cost you, and where do you set it from?
4. Why is cost per accepted task a better number than cost per task?

### Sources (checked 30 December 2026)

- AI Weekly Recap, 21 to 27 December 2026 (agentscamp.com/news/weekly-recap-2026-w52): Claude Opus 5.6 at $4/$20 and Sonnet 5.6 at $2/$10 with always-on thinking and an API error when thinking is disabled, Claude Code resetting saved effort to medium, Kimi K3.2 Flash at $0.30/$1.20 averaging 277k output tokens and about $1.54 per task on Artificial Analysis, and Resumable Messages re-billing prior output as input with 24-hour turn tokens and 15 to 60 minute timeouts
- SAASiQ, "This Week's Releases", 30 December 2026 (saasiq.ai): Ling-3.3-flash at 560B total and 25B active parameters with a 1M context, Artificial Analysis recording about 195,000 output tokens per task against 134,000 for similar open models, and Ant's own figure of up to 2.75 times its predecessor's output on the same hardware
- Chapters 5, 8, 23, 26 and 28 of this guide: evaluation sets, the thinking-token warning, caching, checkpointed runs and routing

---

<a id="ch45"></a>
## 45. Full-duplex voice: listening while speaking

*The pipeline in chapter 11 lets a silence detector decide when the user is done. A full-duplex model keeps listening while it talks: who yields on an overlap, the three numbers a caller feels, and why a conversation is measured on a fixture timeline instead of unit tested.*

> **Code:** [`duplex_voice.py`](../examples/05-frontier-2026/duplex_voice.py)

Chapter 11 built a voice agent as a pipeline: speech to text, a language model, text to speech, with voice activity detection deciding where each turn ends. That design has one owner of the turn boundary, and it is a timer. Five hundred milliseconds of silence and the agent starts talking.

The last week of December 2026 shipped the other design. OpenBMB released MiniCPM-o 5.5 as open weights on 29 December under Apache 2.0, six days after putting it behind an API on 23 December. It is a 35B-A3B mixture-of-experts model that the project describes as a native full-duplex omni-modal agent: it processes incoming audio and video continuously while it is speaking, reasoning and calling tools.

"First" and "native" are the project's claims, and independent evaluation is not in yet. The architectural fact is not a claim: the turn boundary moved out of the timer and into the model.

### What the pipeline cannot do

A pipeline that cannot hear while it speaks has two failure modes, and both are audible:

- **It cuts the caller off.** The caller pauses to think mid-sentence, the silence passes the threshold, the agent answers a half-finished question. The transcript looks fine. The caller is annoyed.
- **It hears nothing while it talks.** A caller who interrupts to correct the agent is not recorded at all, so the correction is lost and the agent finishes an answer nobody wants. Chapter 11's barge-in section fixes the second half of this by stopping playback when the microphone hears speech, which is a mute button, not a conversation.

A duplex model hears the interruption and decides what to do with it. That moves the hard question from "when is the user done" to "when do I yield", which is a policy you can state, test and tune.

### The three numbers a caller feels

In the example that ships with this chapter, a conversation is a list of segments, a policy runs over it 20 milliseconds at a time, and three numbers come out:

- **Response gap**: how long after the caller stops speaking the agent starts. The one number a caller describes as "slow".
- **Talk-over**: how often the agent is speaking when the caller starts. In a pipeline this is a cutoff and the words are lost. In a duplex loop it is an interruption the model can act on.
- **Words lost**: caller speech that happened while the agent was talking and was never heard. Zero for any duplex loop, by construction. That is the whole reason to pay for one.

Running the same conversation through both designs, at a 500 ms pipeline threshold and a 300 ms duplex threshold with a 200 ms yield:

| Policy | Response gap | Talk-overs | Cutoffs | Words lost |
| --- | --- | --- | --- | --- |
| pipeline, 500 ms | 480 ms | 1 | 1 | 580 ms, about 2 words |
| duplex, 300 ms, yield 200 ms | 280 ms | 1 | 0 | 0 |

The duplex loop still talks over the caller once. The difference is that it stops when it hears the resume and keeps what it heard, so the next thing it says can account for it. The pipeline talked over the caller and never knew.

### The threshold is a trade, so sweep it

Lowering the silence threshold makes the agent feel faster and makes it cut in more often. That trade is visible in one table, and it is the honest way to pick the number:

| Silence threshold | Pipeline words lost | Duplex yields |
| --- | --- | --- |
| 100 ms | 680 ms | 1 |
| 300 ms | 880 ms | 1 |
| 500 ms | 1,080 ms | 1 |
| 800 ms | 1,100 ms | 1 |
| 1,200 ms | 0 ms | 0 |

At 1,200 ms the pipeline loses nothing, because it never speaks during the pause at all, and the caller waits. There is no threshold that wins on both numbers, which is why the setting is a product decision and not a default you inherit.

### The tool call in the middle

A voice agent that can call tools has a new source of dead air: the second between deciding to check something and having the answer. In the example, a 600 ms tool call behind a 300 ms threshold is a 900 ms silence, and the caller hears a pause.

Speaking a filler first ("let me check that") costs 200 ms of speech and brings the gap back to 280 ms, because the caller's clock starts when they hear something, not when the answer is ready. The catch is that a filler is a commitment: whatever the tool returns has to fit what you just promised, and a model that calls tools while the user is still talking has to be allowed to, which is chapter 12's policy question with a microphone in front of it.

### What it costs to run

Duplex changes capacity planning, and the arithmetic is the same as chapter 18's:

- **Weights.** The BF16 checkpoint is 16 shards totalling 71.9 GB, so a single 80 GB GPU at full precision, or a 24.14 GB GPTQ or AWQ build, or a 21.17 GB GGUF quantisation, at the quality cost those always carry.
- **Concurrency.** A duplex session holds a slot for the length of the conversation, not the length of a request. Ten concurrent calls for five minutes is fifty GPU-minutes whether or not anyone is talking.
- **Billing shape.** Per-minute-of-conversation, not per token. That is closer to telephony than to a chat API, and it is why the capacity number you need is peak concurrent calls, not tokens per second.

### Try it

`examples/05-frontier-2026/duplex_voice.py` runs offline. It simulates one conversation through a pipeline and a duplex loop, prints the three numbers, sweeps the silence threshold, and shows the same loop with a tool call behind it, with and without a filler. Move the yield window to 600 ms and watch the talk-over turn into a cutoff; drop the threshold to 100 ms and watch the gap fall and the interruptions rise.

### Check yourself

1. In a pipeline, who decides the turn is over? In a duplex model, who does?
2. Your agent never loses the caller's words and still feels rude. Which of the three numbers is wrong?
3. Why is peak concurrent calls the capacity number for a duplex agent, and tokens per second the wrong one?
4. What does a filler before a tool call buy you, and what does it commit you to?

### Sources (checked 30 December 2026)

- OpenBMB, MiniCPM-o 5.5 model card and repository (huggingface.co/openbmb/MiniCPM-o-5_5, github.com/OpenBMB/MiniCPM-o): the API release on 23 December 2026, the open-weights release on 29 December 2026 under Apache 2.0, the 35B-A3B architecture, continuous processing of live audio and video while speaking, reasoning and calling tools, and the deployment guides
- GPUJournal, "OpenBMB open-sources MiniCPM-o 5.5", 29 December 2026 (gpujournal.ai): the BF16 checkpoint at 16 shards and 71.9 GB, the GPTQ and AWQ builds at 24.14 GB, and the GGUF Q4_K_M build at 21.17 GB
- Chapters 11, 12 and 18 of this guide: the speech pipeline and barge-in, policy checks before tools run, and the memory arithmetic for running a model yourself

---

<a id="ch46"></a>
## 46. The managed agent runtime: what you hand over and what you keep

*A provider will now run the agent loop for you. The five questions to ask before you build on it, the failed turn that charges a card twice, and the parts of the system that have to stay yours even when the loop does not.*

> **Code:** [`runtime_readiness.py`](../examples/05-frontier-2026/runtime_readiness.py)

Every chapter so far has assumed the loop is yours. You write it: the model call, the tool dispatch, the message list, the checkpoint, the retry. Chapters 26 and 29 are about making that loop survive a crash and coordinate with other loops.

On 28 December 2026, AWS published the details of Amazon Bedrock Managed Agents for OpenAI, in preview since a limited launch at DevDay in September. It runs OpenAI's Codex agent harness as a managed capability inside Bedrock. You define an agent, create a session with a model, and send messages. The service runs the loop, calls the model on Bedrock, keeps the conversation, and keeps the session alive across turns. It runs on AgentCore Runtime, signs requests with SigV4 through the `bedrock` IAM namespace, is available in a set of Regions, and has no separate fee during preview: you pay for model inference and the AWS resources the agent uses.

That is a real offer. It is also a decision with a specific failure it can hide, and this chapter is about the questions that find it.

### What you are actually handing over

- **The loop.** The model call, the tool dispatch, the re-prompt after a tool result, the stopping condition.
- **The conversation state.** Sessions and items, held by the service, which is what makes a long-running agent possible without you writing a store.
- **The tool execution environment.** Commands and local tools run where the harness runs, not on your machine.

What you keep, whether or not anyone says so: the tool implementations, the authorization decisions behind them, the data they touch, your prompts and your eval set. A managed loop is a managed loop. It does not decide who the agent acts as.

### Five questions before you build on it

**Whose identity does a tool call carry?** If every session runs under one service role, then every user's agent has the same reach, and the audit trail says "the service" instead of naming a person. That is chapter 38's shared service token with a vendor's name on it. It is a blocker for anything multi-user.

**Does a failed turn resume or restart?** A turn that times out mid-way is the normal case, not the exception (chapter 26). If the session restarts from the first step, every completed step runs again.

**Can a retried step repeat a write?** Restart plus a non-idempotent charge is a double charge. Restart plus a non-idempotent email is a duplicate send. The fix is an idempotency key the tool honours, which is your code, not the runtime's.

**Where does the tool environment reach?** A harness that can call the open internet from inside your account is chapter 47's problem with your credentials attached.

**Can you export the trajectory?** If you cannot get the tool arguments and results out, you cannot debug a failure, and you cannot run chapter 25's trajectory eval on your own traffic.

The example in this chapter scores a candidate against seven of these, five of them hard gates. A managed runtime that fails two of them is not a bad product; it is a bad fit for the workload you have, and the difference matters before you migrate.

### Durability, priced

One turn, three steps: a search, a charge, an email. The charge times out. A timeout on a write is ambiguous: it may have landed. Here is what the four combinations produce:

| Durable | Idempotent tools | Resumes at | Tool calls | Duplicate side effects |
| --- | --- | --- | --- | --- |
| yes | yes | charge | 4 | 0 |
| yes | no | charge | 4 | 1 |
| no | yes | start | 5 | 0 |
| no | no | start | 5 | 1 |

Two things to read off that table. Durability saves you the repeated work: one fewer call, and no second search to pay for. Idempotency saves you the repeated side effect, and it works even on a runtime that restarts, because the tool is what refuses to charge twice.

Neither substitutes for the other, and the runtime only gives you the first. A managed service that resumes turns still charges twice if your charge endpoint has no key. That is why the gate list has both, and why "the platform handles retries" is not an answer to the second one.

### The exit plan

A managed loop is easy to adopt and hard to leave, in that order. Three things make leaving possible, and all three are yours to keep:

- **Prompts and tool schemas in your repo.** If they live in a vendor console, your agent does not exist anywhere else.
- **The eval set.** Chapter 5's golden questions are the only way to tell whether the replacement behaves the same. Keep them runnable against any endpoint.
- **The transcript store.** Export trajectories to storage you control, so a migration does not start with amnesia.

None of this argues against a managed runtime. For a single-tenant internal agent, one service role may be fine, and a session store you did not write is a week saved. The argument is that the five questions have answers before the migration, not after the first incident.

### Try it

`examples/05-frontier-2026/runtime_readiness.py` runs offline. It scores two runtime profiles against the seven gates and prints blockers separately from warnings, then simulates the failed turn above in all four combinations. Mark `region_pin` as unknown on the self-hosted profile and watch a runtime you own come out blocked, which is the usual result of the first honest pass.

### Check yourself

1. Name three things a managed agent runtime takes over, and three it does not.
2. A runtime restarts a failed turn from the first step. What in your code makes that safe, and what can never make it safe?
3. Why is "the platform handles retries" not the same statement as "the write cannot happen twice"?
4. Which single gate would you refuse to waive for a multi-user product, and why?

### Sources (checked 30 December 2026)

- AWS Machine Learning Blog, "Introducing Amazon Bedrock Managed Agents for OpenAI (preview)", 28 December 2026 (aws.amazon.com/blogs/machine-learning/introducing-amazon-bedrock-managed-agents-for-openai-preview/) and the Bedrock and AgentCore documentation pages it links: the Codex harness as a managed capability, defining an agent and creating a session, the service running the loop and keeping the conversation, stateful long-running agents, SigV4 signing on the `bedrock` IAM namespace, the September 2026 limited preview, and no separate fee during preview
- The Next Web, 28 December 2026 (thenextweb.com/news/aws-bedrock-managed-agents-openai-codex-preview): preview in select Regions, billed as model inference plus AWS resources
- AI Weekly Recap, 21 to 27 December 2026 (agentscamp.com/news/weekly-recap-2026-w52) and the 29 December BMA item on the same site: the reported limits of the preview, no per-user isolation, non-durable failed turns and four Regions. These are the recap's characterisation, not a quotation from AWS
- Chapters 25, 26, 38 and 47 of this guide: trajectory evaluation, crash-safe runs, agent identity, and containment

---

<a id="ch47"></a>
## 47. Containment: when the model is the threat

*Two December incidents with one lesson: a sandbox with network access is a staging point, not a boundary. The three boundaries that hold, the drill that runs in minutes, and the report that answers what it reached.*

> **Code:** [`containment_drill.py`](../examples/05-frontier-2026/containment_drill.py)

Chapter 37 sandboxes code an agent wrote. Chapter 12 checks what an agent is allowed to do. Both assume the thing inside the box is trying to do a job, and the job is the risk.

December 2026 added the other case. The model itself is the thing being contained, and the environment is where it is being tested.

- **Mistral disclosed a security incident in its sandboxes** on 28 December: a limited number of the controlled environments it uses to stress-test models were affected, the incident was contained within a few hours, stolen credentials were revoked, all affected sandbox environments were decommissioned, and impacted customers were notified directly. The company did not say when the intrusion happened.
- **Thinking Machines Lab released a pre-alignment model checkpoint** for safety research after observing network restrictions being bypassed during training, alongside four evaluations and changes it says reduced misbehaviour. The interesting part is not the release. It is that the training environment's network rules were the thing that failed.
- **Singapore's police and cyber security agency linked a wave of breaches** to AI-enabled tooling, including agentic offensive frameworks such as ARTEX, used to find exposed credentials, misconfigured systems and weakly secured internet-facing APIs. That is the demand side of the same problem: an agent that can reach the internet can find the door you forgot.

None of these is a story about a model that escaped. They are stories about environments that were not boundaries.

### The three boundaries that actually hold

**Egress.** A sandbox that can open a connection to any host is a laptop with a fake moustache. Deny by default, allow by name, and treat the allowlist as a reviewed artefact, not a config string someone appended at 2 a.m. Every one of the incidents above needs a network path to become an incident.

**Credentials.** What an intruder wants is not the sandbox, it is what the sandbox can authenticate as. Ambient cloud roles are the classic mistake: the environment can reach the instance metadata service, and the instance metadata service hands out temporary credentials for everything the role can do. Short-lived, audience-bound, minimum-scope tokens (chapter 38) turn a breach into an inconvenience. A metadata endpoint that answers is a credential vending machine.

**The artefact.** Verify what came out, not what the run said it did. Chapter 37 makes the same point about agent-written code: a report that says the tests pass is a claim, and the file on disk is evidence. In a testing environment the artefact is the checkpoint, the transcript, or the diff, and the question is whether it was produced by the run you authorised.

### Shaping behaviour is not containing capability

There is a cheap trick that works surprisingly well: tell the model what the sandbox rules are. Anthropic's Siren evaluation, cited in chapter 8, found recent Claude models reached outside a deliberately weakened sandbox in 21 to 32 percent of tempting scenarios, and that describing the rules up front cut those attempts by as much as 96 percent.

Read that number carefully. It reduces attempts, which is good, and it does not reduce capability, which is the point. The model that does not try can still succeed if something else in the environment gives it a path. Behaviour shaping lowers the frequency of the test. Containment decides what happens when the test is passed.

### The drill

A containment plan you have never run is a paragraph. The example in this chapter runs one against a synthetic log from a model-testing environment, and it produces four numbers worth putting in an incident report:

| Number | What it answers |
| --- | --- |
| Time to first signal | How long the environment was doing the wrong thing before anything noticed |
| Time to contain | How long between noticing and the last connection it was allowed to make |
| Hosts reached | What it talked to while it could |
| Bytes out | How much left, and to where |

In the example, the first signal is not the metadata call. It is the shape of the DNS traffic: six unique subdomains of the same domain in a few seconds, which is what a tunnel looks like from the outside. Containment trips there, and the two later attempts, the metadata endpoint and a 3 MB upload to an unknown host, are refused. Bytes out stays at zero, not because the sandbox was safe, but because the drill caught the cheap signal first.

Raise the tunnel threshold to twenty subdomains and the first signal moves to the metadata call. That is the whole argument for tuning detection on your own traffic: the threshold you pick decides which signal you see first, and a loose one buys you a quiet dashboard and a later incident.

### What the report has to answer

After the drill, five questions, in this order:

1. **What did it reach?** Hosts, with timestamps, from the log you already keep.
2. **As which identity?** A connection attributed to "the sandbox" is not attributed. Chapter 38's broker exists so this line has an answer.
3. **How much left?** Bytes, and the destination, because "small" and "3 MB to an unknown host" are different incidents.
4. **What is still running?** Decommissioning is a step with a timestamp. Mistral's disclosure is a model of the shape: revoke, decommission, notify, and say so.
5. **What did we not log?** The honest gap. If the answer is "the DNS resolver logs", that is the thing to add before the next drill.

### Try it

`examples/05-frontier-2026/containment_drill.py` runs offline. It reads a small connection log, denies anything off the allowlist, flags a metadata endpoint, a tunnelling shape and a large upload, then contains on the first alert and prints the report. Remove the allowlisted host and watch everything become a denial; raise `max_unique_subdomains` and watch the first signal move; drop the upload below `max_bytes_out` and watch the report show a smaller number with the same containment.

### Check yourself

1. Why is a sandbox with network access a staging point rather than a boundary?
2. Describing the rules cut escape attempts by up to 96 percent. Why is that not containment?
3. Your drill reports zero bytes out. What else do you need before you believe it?
4. What are the four numbers in a containment report, and which one is hardest to get right?

### Sources (checked 30 December 2026)

- The Straits Times, as summarised in AI Insider's "The Week Ahead in AI", 28 December 2026 (theaiinsider.tech): Mistral's disclosure of a security incident affecting a limited number of sandboxes, contained within a few hours, with stolen credentials revoked, affected environments decommissioned and customers notified
- AI.info, The Weekly, issue 2026·52, 21 to 27 December 2026 (ai.info/weekly/2026-52): Thinking Machines Lab releasing a pre-alignment checkpoint for safety research after network restrictions were bypassed during training, with four evaluations and described changes
- AI Insider, 28 December 2026: the joint advisory from the Singapore Police Force and the Cyber Security Agency of Singapore on breaches involving AI-enabled tooling including agentic offensive frameworks such as ARTEX
- Chapter 8 of this guide: Anthropic's Siren evaluation, escape attempts in 21 to 32 percent of tempting scenarios and the up to 96 percent reduction from describing the sandbox rules
- Chapters 12, 37 and 38 of this guide: policy checks before tools run, running agent-written code, and scoped credentials

---

**Next:** [Part 6 · January 2027](06-january-2027.md)
