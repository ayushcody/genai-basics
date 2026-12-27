# 28. Model routing and fallbacks: the cheap path and the safe path

Chapter 8 said to pick a tier per workflow rather than one model for everything, and chapter 23 showed what a request costs. This chapter is the mechanism: how a request ends up at a model, what happens when that model is unsure or down, and how to know whether the routing paid for itself.

## Two decisions, in this order

Routing looks like one decision and is really two.

**Capability first.** A task that needs tool calling, a long context, or reasoning cannot go to a model that lacks it, whatever the price. So the first filter is a capability check, not a confidence score:

```python
def route(capability, models):
    return [m for m in models if capability in m.capabilities]
```

**Price second.** Among the models that can do the job, try the cheapest and move up. That is the cascade. `examples/03-in-production/model_router.py` does exactly this: `summarise` starts at the mid tier because the small model does not advertise it, and `reason` goes straight to the frontier because nothing below it qualifies.

Order matters. A router that scores confidence first will eventually send a tool-using task to a model that cannot call tools, and the failure looks like a bad answer rather than a missing capability.

## What confidence is worth

A cascade needs a signal that says "this answer is not good enough, spend more". There are four, in rough order of trustworthiness:

- **A verifier.** A cheap check on the output: does the JSON validate (chapter 27), do the citations resolve (chapter 20), does the tool result match the claim. This is the only signal that measures the answer rather than the model's mood.
- **Log probabilities**, where the API exposes them, aggregated over the answer's tokens. Useful for classification and extraction, close to useless for long prose.
- **A self-reported score.** Asking the model to rate its own confidence. Cheap, and poorly calibrated: models are confidently wrong at a rate that makes an uncalibrated threshold worse than none.
- **A task-specific classifier** trained on your own labelled traffic. The most work, and the best signal once you have a few hundred examples.

Whichever you pick, calibrate it on your data before trusting it. Chapter 25's graders are the tool: run the cheap tier over questions you know the answers to, and look at what a confidence of 0.6 actually means for accuracy on your task. If 0.6 means 55 percent correct, your threshold is a random number with a decimal point.

## Fallback is not escalation

Two things go wrong and they need different responses.

- **Unsure**: the call worked, the answer is weak. **Escalate** to a stronger model, and count the extra cost.
- **Broken**: timeout, rate limit, server error, a model retired last week (chapter 8). **Fall back** to another model that can do the same job, ideally one from a different provider, and retry once before giving up.

A cascade conflates them if you are not careful. In the example, request `r4` never got an answer from the mid tier because the call timed out; the router moved to the frontier and succeeded. That is a fallback. Request `r2` got an answer at 0.55 confidence and escalated. That is an escalation. Both show up as "two attempts" in a cost report, and they mean different things in a reliability report.

## Measuring it honestly

The number to optimise is **cost per successful task**, not cost per call. A cheap model that needs two retries and a human correction is more expensive than the expensive one that got it right. OpenAI's own migration guidance makes the same point: compare quality, latency and cost per successful task, including usage from retries and corrections.

The example measures six requests at three thresholds against a baseline where everything goes to the frontier model:

| Setting | Cost | Wrong answers |
| --- | --- | --- |
| threshold 0.3 | $0.0709 | 2 of 6 |
| threshold 0.6 | $0.0999 | 1 of 6 |
| threshold 0.9 | $0.1123 | 1 of 6 |
| always frontier | $0.1108 | 0 of 6 |

Read the table in both directions. The cheap threshold saves a third of the cost and ships two wrong answers. The careful threshold costs more than sending everything to the top tier, because it escalates almost every request and pays for both models. The useful setting is somewhere in the middle, and where exactly is a decision about what a wrong answer costs you, not a decision the router can make.

The one wrong answer that survives every threshold is request `r6`: the small model answered with high confidence and the wrong category. No confidence gate catches that. Evals per tier (chapter 25) do, because they compare the cheap model's output to a known answer instead of asking it how it feels.

## Three traps

- **Switching models mid-conversation kills the cache.** Prompt caches are per model and per provider (chapter 23). Escalating on turn four pays the write premium again for a prefix you had already cached.
- **A fallback that is slower than a failure.** If the second model takes eight seconds and your timeout is five, the user gets an error anyway. Budget the whole chain, not each call.
- **Silent downgrades.** A router that quietly serves the cheap model when the good one is rate limited will look fine in your dashboards and wrong in your product. Record the model that answered on every response, and alert when the mix shifts.

## Try it

`examples/03-in-production/model_router.py` runs offline with three tiers, scripted replies and a capability table. It routes six requests, shows the path each one took (`small -> mid`, `mid -> frontier` after a timeout), prices every attempt including the ones that produced nothing, and sweeps three confidence thresholds so you can see the cost and the wrong answers move in opposite directions.

## Check yourself

1. Why does capability filtering come before confidence scoring?
2. A request escalates from the cheap model to the frontier model. Which cost did you just add, and how would you know whether it was worth it?
3. Your router reports a 40 percent cost saving. Name two numbers you would ask for before believing it improved anything.

## Sources (checked 19 December 2026)

- OpenAI, deprecations page, migration guidance: compare quality, latency and cost per successful task, including retries and corrections (developers.openai.com/api/docs/deprecations)
- Prompt caches being per model and per organisation: chapter 23 of this guide
- Calibrating a judge and per-tier evals: chapter 25 of this guide
