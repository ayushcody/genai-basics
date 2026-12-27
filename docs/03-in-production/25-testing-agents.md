# 25. Testing agents: trajectories, graders, pass^k

Chapter 5 built evaluation for prompts and RAG: a golden set, a score, a regression run. An agent adds a second axis. It can reach the right answer by luck, and it can do careful, sensible work and still end somewhere wrong. One number cannot see both, so agent evaluation measures three things: the outcome, the path, and whether the path repeats.

## The three axes

- **Outcome**: is the world in the right state at the end? tau-bench does this literally, comparing the final database against an annotated goal state, and multiplies that by whether the user was told the necessary facts.
- **Trajectory**: which tools ran, with which arguments, in which order, and did any of them break a rule on the way?
- **Consistency**: run the same task k times. Does it pass every time?

## Why the outcome alone lies

Two runs can end in the same place with very different quality behind them:

- The agent searched six documents, ignored all of them, guessed, and happened to be right. Next week it guesses wrong.
- The agent refunded the order correctly but never confirmed with the user, which the policy required. tau-bench notes the reward is a necessary but not sufficient condition for success for exactly this reason.
- The agent got there by editing a test to match its output. The end state looks fine; the repo does not.

A trajectory grader catches all three. It is also the only thing that can tell you *where* a run went wrong, which is what you need to fix it.

## Grading a trajectory

Compare the run's tool calls against a gold trajectory. Two numbers, borrowed from retrieval:

- **Tool precision** = calls that belonged in the gold set / calls made. Low precision means wasted or unsafe actions: the extra `search` calls, the `manual_credit` nobody asked for.
- **Tool recall** = gold calls that happened / gold calls. Low recall means a step was skipped, usually the boring one: the policy check, the confirmation, the verification read.
- **F1** combines them when you need one number, but keep both: they fail differently and the fix differs.

Match on tool name plus the arguments that matter (`order_id`), not on the whole JSON blob. Then score the plan separately from the execution:

| | plan wrong | plan right |
| --- | --- | --- |
| **execution right** | lucky | good |
| **execution wrong** | lost | fumbled |

Plan score compares the intended step sequence against the gold one (longest common subsequence is enough). Execution score is the share of planned steps that succeeded. Splitting them is what turns "the agent is bad" into "the agent chose the wrong tool" or "the right tool kept failing".

## pass^k: reliability, not luck

`pass@k` asks whether at least one of k attempts works, which is the right question for code generation where any working solution counts. Agents are the opposite: a customer-service agent that works one time in three is broken.

tau-bench introduces **pass^k**: the chance that *all* k independent trials succeed, averaged over tasks. With n recorded runs and c successes:

```
pass^k = C(c, k) / C(n, k)      pass@k = 1 - C(n - c, k) / C(n, k)
```

The numbers move fast, which is the lesson. Four successes out of five runs gives pass^3 = 0.4 and pass^5 = 0. Two of three gives pass^3 = 0. In tau-bench's own results, gpt-4o with function calling reached about 61 percent on retail at pass^1, and its pass^8 fell to roughly 25 percent: the same agent, asked to be reliable, is a different agent.

Practical rules:

- Fix k before you run, and record every run, not the best one.
- k = 3 is the cheapest setting that separates "works" from "works sometimes".
- Report pass^k next to pass^1. The gap is the variance your users will feel.

## Calibrating a judge

Some things code cannot grade: was the answer helpful, was the plan sensible, did it explain itself. That is where a model judge earns its place, and where it needs checking against humans.

The MT-Bench study is the reference point: strong judges agree with human preference over 80 percent of the time, about as often as humans agree with each other, while carrying position bias (favour the first answer), verbosity bias (favour the longer one) and self-enhancement bias. Its mitigations are cheap: swap the order and require agreement both ways, give the judge a reference answer, ask for chain of thought.

Then calibrate. Take 30 to 50 graded cases, have a human label them, and report:

- **agreement rate** between judge and human
- **the disagreements, listed**, with the case id and both labels
- **kappa**, if you want one number that accounts for chance agreement

Report the disagreements rather than averaging them into a score. A judge that fails the same way every time is fixable; a single agreement figure hides the pattern. Agent-as-a-Judge, which grades a trajectory with an agent rather than a single prompt, reports 90 percent alignment with human consensus against 70 percent for a plain LLM judge on its benchmark, and reports the disagreement rate between its own human evaluators (10 to 30 percent) as the honest baseline.

## What to keep in CI

- A dozen golden tasks with real end states, including two that must be refused.
- Recorded runs committed next to the tasks, so a grader change is testable without spending tokens.
- Deterministic graders in CI on every change; the model judge nightly, on a sample, with its calibration rechecked when the judge model changes.
- A cost line: an agent eval is many model calls per task. Chapter 23's batching is how the nightly run stays cheap.

## Try it

`examples/03-in-production/trajectory_eval.py` runs offline. It holds one gold trajectory and three recorded runs: one clean, one that reached the right answer through the wrong tools, and one that chose the right plan and failed to execute it. It scores tool precision and recall, plan and execution separately, then pass^k over recorded runs, then compares a judge's labels with human labels and prints the cases they disagree on instead of an average.

## Check yourself

1. A run ends with the correct final state. Name two ways it can still be a failing run.
2. Why does an agent with 80 percent pass^1 end up near 50 percent at pass^3 if its failures are independent?
3. Your judge agrees with humans 85 percent of the time. What else do you need before you trust it in CI?

## Sources (checked 15 December 2026)

- tau-bench, "A Benchmark for Tool-Agent-User Interaction in Real-World Domains": database-state comparison with annotated goals, the reward as action times output, the pass^k definition and its estimator, gpt-4o at about 61 percent pass^1 on retail and about 25 percent pass^8 (proceedings.iclr.cc/paper_files/paper/2025/file/1b126cc38b8638e07bef37e7b2bb72bf-Paper-Conference.pdf)
- tau2-bench, "Evaluating Conversational Agents in a Dual-Control Environment": pass^k as the fraction of k independent runs that succeed, and a decomposed diagnosis across task modes (arxiv.org/abs/2506.07982)
- Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena": over 80 percent agreement with human preference, position, verbosity and self-enhancement biases, and the swap-order and reference-guided mitigations (arxiv.org/abs/2306.05685)
- "Agent-as-a-Judge: Evaluate Agents with Agents": trajectory-level judging, 90 percent alignment against 70 percent for LLM-as-a-Judge, and 10 to 30 percent disagreement between human evaluators (arxiv.org/abs/2410.10934)
