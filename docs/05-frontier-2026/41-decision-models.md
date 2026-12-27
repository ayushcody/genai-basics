# 41. Decision models: a probability instead of a paragraph

Ask a chat model a yes or no question and you get a paragraph. Somewhere in it is the answer, and your code picks the answer out with a string match, a JSON schema (chapter 27) or a second model. You pay for the paragraph, you wait for the paragraph, and you parse the paragraph.

December 2026 shipped the obvious alternative. Google's Gemini Decision 2 is a model whose output is zero tokens: you send a question over text, images, video, audio or a PDF, and it returns a calibrated probability between 0 and 1 with a confidence score. One request can evaluate up to 1,000 independent questions over a shared input of up to 262,144 tokens, at $0.10 per million input tokens and nothing for output, because there is no output.

Salesforce, Nvidia and GitHub all shipped decision models in the same weeks. This is a category now, not a quirk of one API.

## What a decision model is for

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

## Calibration is the whole promise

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

## Set the threshold from the cost, not from 0.5

A 0.5 cut is a statement that a false positive and a false negative cost the same. They rarely do. If letting a bad action through costs 20 times a false alarm, the threshold is not 0.5:

`threshold = cost_false_positive / (cost_false_positive + cost_false_negative)`

That is 20/21, about 0.95, for a 20:1 asymmetry. The formula is a one-liner and it is the difference between a gate that protects you and a gate that looks like it does.

The second lever is the **abstain band**. Between 0.4 and 0.6 the model is telling you it does not know. Send that slice to a bigger model, a human, or a safe default, and measure how big the slice is. A decision model that abstains on 30 percent of traffic is not a failure, it is a routing table: you now know exactly where the cheap path ends.

## Three traps

1. **A thousand questions are not a thousand independent judgements.** One shared input and one prefill is what makes this cheap, and it is also what makes a bad input poison every verdict at once. Validate the shared input once, before you fan out the questions.
2. **A calibrated number from the wrong distribution is a confident wrong number.** Drift is chapter 34's problem and it does not go away because the output is numeric.
3. **No output tokens does not mean no failure modes.** The failure moves from "the model wrote a bad paragraph" to "the model scored a truncated or misparsed input", which is quieter. Log the input hash and the score together, so a bad run is reconstructable.

## What it changes about your bill

An LLM-as-judge call at a mid-tier model costs dollars per thousand decisions and hundreds of milliseconds each. A decision model costs a fraction of a cent per thousand and answers in one prefill. That changes which decisions are worth making: at a tenth of the price you can score every request instead of a sample, and you can afford to run the same rubric at the input and at the output.

It does not change what a score is worth. A number you have not calibrated is a guess with a decimal point.

## Try it

`examples/05-frontier-2026/decision_gate.py` runs offline. It scores a small labelled set, sets the threshold from the cost asymmetry, routes the middle band to abstain, and prints a reliability table with the expected cost of two thresholds side by side. Move the false negative cost up and watch the threshold fall; narrow the abstain band and watch the abstain count fall while the expected cost rises.

## Check yourself

1. Why is the output of a decision model cheaper than the output of a chat model, in more than one sense?
2. Your false alarm costs 1 unit and a miss costs 9. What threshold, and what happens to the number of false alarms if you use 0.5 instead?
3. What does an abstain band protect you from, and what does it cost you?
4. You score 1,000 questions over one document and 40 come back wrong. Where do you look first?

## Sources (checked 27 December 2026)

- Gemini API documentation, "Gemini Decision 2" (aistudio.google.com/docs/models/gemini-decision-2): the Decisions API, yes/no, single-select and rubric question types, calibrated probabilities with confidence, up to 1,000 questions over 262,144 input tokens, zero output tokens, $0.10 per million input tokens, no batch support
- Salesforce Koa Decisions preview and the Artificial Analysis Decision Index, as reported in December 2026 roundups (thursdai.news/releases/2026-12): a second vendor shipping the same shape
- Chapters 28, 34 and 40 of this guide: routing, online evaluation and action oversight, the three places a decision model fits first
