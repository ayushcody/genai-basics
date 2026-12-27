# 43. Agents that keep working: remote fleets, quotas and the bill

Everything in this guide so far assumes an agent that runs while somebody is watching. You send a task, it works, you read the result. When you close the tab, it stops.

The last two weeks of December 2026 moved that assumption. Google opened Antigravity's Remote Agents to every personal Google account, including the free tier. The session runs in an isolated, Google-managed cloud environment instead of on your laptop, so it keeps working when you close the browser, put the machine to sleep, or switch from desktop to phone. The same product runs scheduled automations and parallel `/swarm` teams in the background.

The unit of work changed. It used to be a turn. Now it is a fleet that runs while you are asleep, and the questions that matter are the ones a fleet asks: who is allowed to start work, how much can it spend, how does it avoid doing the same job twice, and who reads what it produces.

## What is actually running

The Antigravity documentation is specific about the shape, and the shape is the lesson:

- **Execution is remote and isolated.** Attached resources are the GitHub repositories, Drive files and uploads you connect. Your local machine does not need to stay on.
- **Setup is code.** Setup scripts, `/env-setup`, environment variables and network secrets are configured once and reused by every session.
- **Rules and skills are files.** An `AGENTS.md` and repo or uploaded skills load into every run, which is how a fleet gets consistent behaviour instead of a hundred different interpretations.
- **Work is scheduled and parallel.** Automations run on a cadence; `/swarm` runs teams of agents on the same task in parallel.
- **Some of it is free and some of it is not.** Personal accounts are supported on the free tier, but cloud automations need a paid plan, and work accounts need an administrator to turn hosted remote agents on, which is off by default.

None of that is exotic on its own. Together it means a solo developer can now run, overnight and from a phone, what used to need a small team with a build server.

## The new failure modes

A fleet fails differently from a single agent, and each failure has a bill attached:

1. **The runaway loop.** An agent that retries a broken step every two minutes costs nothing visible per call and something real per night. Chapter 26's spend ceiling is the control; without one, the only stop is the invoice.
2. **The same job twice.** Two workers pick the same task because both saw it as unclaimed. You pay twice, you get a conflict, and a human merges it by hand. A claim with a lease, held in one place, is the fix.
3. **The review bottleneck.** A hundred agents can produce more diff than one person can read. Reported examples from the last week of December include a 70 agent run that burned over 12,000 vCPU-hours and a swarm of more than 100 agents building a 3D city model. Impressive, and unreadable without a plan for review.
4. **The quota wall.** Cloud agents draw on the same quota and credit ceilings as everything else you run. A fleet that hits the wall mid-task leaves half-finished work in a state nobody designed.

## Four rules that keep a fleet honest

- **A budget before a task.** Per task ceiling, times concurrency, times hours. Chapter 26 puts the ceiling inside the runner; a fleet needs the same number one level up, and a halt that fires in code rather than in a dashboard.
- **A claim table with leases.** One row per task, a worker id, an expiry. Claiming an expired lease is allowed; claiming a live one is refused. This is the cheapest concurrency control there is, and it is the difference between a swarm and a stampede.
- **Checkpoints at task boundaries.** A killed fleet should resume, not restart. Every task writes its result and its status before the next one starts.
- **A human gate on the irreversible.** Sandboxing (chapter 37) and approvals (chapter 30) do not stop mattering because nobody is watching. They matter more: the review queue is the only place a bad decision gets caught, so it has to be a queue with owners, not an inbox.

## Measure cost per accepted change

Token spend tells you what you paid. It does not tell you what you got. The fleet metric that survives contact with a budget is cost per accepted change: total spend divided by the changes a human merged, deployed or kept.

Two fleets with the same bill are not the same fleet if one produced four mergeable pull requests and the other produced forty that were closed. Track queue depth and stale leases next to it. A growing queue of unreviewed work is the early warning that the fleet is outrunning its reviewers, which is the failure mode that costs trust rather than money.

## Try it

`examples/05-frontier-2026/fleet_budget.py` runs offline. It runs a small fleet against a task queue with a per task ceiling, a fleet ceiling, a concurrency cap and a lease table, and shows the governor halting on a breach, reclaiming an expired lease, and refusing a double claim. Raise `max_concurrency` past the fleet ceiling divided by the per task ceiling and watch it refuse to start, which is the configuration mistake people make first.

## Check yourself

1. What changes about your monitoring when the agent runs while you sleep?
2. Two workers claim the same task. What is the smallest fix, and where does it live?
3. Your fleet spends $40 and produces two accepted changes. Is that good? What else do you need?
4. Why is the review queue a harder limit than the quota?

## Sources (checked 27 December 2026)

- Google Antigravity documentation, "Remote Agents" (antigravity.google/docs/remote-agents/): isolated cloud execution that survives closing the browser, attached GitHub and Drive resources, setup scripts and secrets, rules and skills, automations and `/swarm` teams, the personal versus work account availability and the administrator flag for hosted remote agents
- Week of 21 to 27 December 2026 roundups (agentscamp.com/news/weekly-recap-2026-w52 and raycfu.beehiiv.com): Google opening Remote Agents to personal accounts on 20 December, a reported 70 agent run using over 12,000 vCPU-hours, and a reported swarm of more than 100 agents building a 3D city model. Both figures are reported by the roundups, not measured here.
- Chapters 26, 30 and 37 of this guide: spend ceilings, approvals and sandboxing, the three controls a fleet inherits
