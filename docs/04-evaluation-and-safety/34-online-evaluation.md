# 34. Online evaluation: sampled judges, honest rates and drift

An offline eval answers "did I break it". It cannot answer "is it still working on the traffic it meets today", because your golden set is a snapshot of the questions you thought of, and production invents new ones every week.

This chapter is the other half: what to measure while the app is live, how to sample a judge without fooling yourself, and how to notice that the input has moved under you.

## Signals you get for free

Before building anything, use what the app already produces:

- **Task success.** The order was placed, the field was accepted, the ticket closed without reopening. This is the only signal that is about the outcome rather than the text.
- **Retry and rephrase rate.** A user asking the same thing again is a failure with no error attached.
- **Escalation rate.** How often a human has to take over (chapter 30's review queue is this signal).
- **Refusal and abstention rate.** Rising refusals are either safety working or helpfulness breaking; you need the rate to tell which.
- **Edit distance between draft and sent text**, where a human sends the draft. This is the cheapest quality score you will ever have.

All of these are counts, not judgements, and none of them can be talked into a better number by a model.

## Sampled judges on live traffic

A judge over every request is expensive and pointless: most requests are boring. Sample.

- **All failures**, because they are rare and they are the ones you will study.
- **A stratified slice of successes**, 1 to 5%, stratified by intent so a rare intent is not drowned by a common one.
- **Store the judge's input, output and score.** A judge you cannot audit is a rumour.

Then calibrate the judge's threshold against human labels, exactly as chapter 25 does offline. `examples/04-evaluation-and-safety/online_eval.py` sweeps four thresholds on 60 labelled samples and gets:

| Threshold | Precision | Recall | F1 | Agreement |
| --- | --- | --- | --- | --- |
| score >= 1 | 0.47 | 1.00 | 0.64 | 0.57 |
| score >= 2 | 0.54 | 0.83 | 0.66 | 0.67 |
| score >= 3 | 0.79 | 0.48 | 0.59 | 0.75 |
| score >= 4 | 0.67 | 0.09 | 0.15 | 0.63 |

The chosen threshold is 2, on F1. Read the row honestly: at that threshold the judge catches 83% of the answers a human called bad, and 46% of what it flags is fine. That is good enough to watch a trend and not good enough to accuse anyone. If your alert depends on a single judged answer, the alert is the problem.

## A rate needs a denominator and an interval

"Refusals are up" is not a finding. Six refusals in 400 requests is 1.5%, and its 95% lower bound, by the Wilson interval, is 0.7%. Forty-two in 400 is 10.5% with a lower bound of 7.9%. Against a 0.8% baseline the first is noise and the second is a real change, and the point estimates alone do not tell you which.

```
lower = (p + z²/2n - z·sqrt(p(1-p)/n + z²/4n²)) / (1 + z²/n),  z = 1.96
```

Alert on the lower bound. A rate alert built on point estimates pages someone every quiet week, and then nobody reads the page.

The same arithmetic applies to a success rate you are proud of: 19 of 20 is 95% with a lower bound near 77%. Small samples make confident claims cheap.

## Canary and shadow

Two ways to compare a change without betting the whole traffic:

- **Canary.** Send a fixed slice to the new prompt or model. Compare the new slice against the old one on the same slice, not against last week's average.
- **Shadow.** Send a copy of live requests to the new version, keep its answer, compare offline. Costs double the tokens for the comparison window and risks nothing.

Both need guardrails that act without a human: roll back on error rate, on a refusal spike, on empty answers, on the latency SLO. A canary with no automatic rollback is an outage you chose to watch.

The trap in both is traffic mix. If the canary slice is one intent and the baseline is all of them, you are comparing intents, not versions. Stratify, or hold the slice fixed and compare like with like.

## Drift

Three kinds, and they are not the same problem:

- **Input drift.** New intents, new languages, longer questions, a new customer segment.
- **Corpus drift.** The documents changed and the index did not, so retrieval is confidently wrong (chapter 20's citations still check out against the stale chunk).
- **Output drift.** The distribution of judge scores moves while the inputs look the same. That is usually a model change, a prompt change or a dependency.

The cheap number for output drift is the population stability index over binned judge scores:

```
PSI = sum over bins of (current% - baseline%) * ln(current% / baseline%)
```

The rule of thumb from scorecard practice: under 0.1 is stable, 0.1 to 0.25 is worth watching, above 0.25 is a shift. It is a convention, not a law, and the value depends on your bins, so compare PSI against your own history rather than against a number from a blog post.

In the example, a quiet week scores 0.010, a week where quality slipped scores 0.105, and the week after a model swap scores 0.701. The first produces no action; the other two produce a ticket each.

Drift is a prompt to look, not a diagnosis. A shift can be a new customer segment asking harder questions, which is good news, or a regression, which is not. The number tells you where to look; it cannot tell you what it means.

## An alert policy you can defend

- **Page** on user-visible failure: hard errors above 1%, a refusal rate whose lower bound is above baseline, empty answers, the latency SLO breached.
- **Ticket** on drift and on slow quality movement.
- **Never page** on a metric nobody can act on at 3am.

Three pages a week that all resolve to "watching it" train everyone to ignore the next one.

## Try it

`examples/04-evaluation-and-safety/online_eval.py` runs offline. It calibrates a judge threshold against 60 labelled samples, shows the same refusal rate at two sample sizes with its lower bound and the resulting decision, and prints PSI for a quiet week, a quality drop and a model swap.

## Check yourself

1. Why does the same refusal percentage lead to different decisions at 400 and 4,000 requests?
2. Your judge agrees with humans 67% of the time. Name one thing it is still useful for.
3. A canary looks better than the baseline. What two things would make you distrust that?
4. PSI jumps to 0.4 after a deploy. What do you look at first, and what would make you roll back?
