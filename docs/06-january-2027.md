# Part 6 · January 2027

Four chapters on the arithmetic behind the January 2027 headlines: how a small draft model makes a big one answer sooner and why that win disappears under load; what a frontier training run costs once you turn parameters and tokens into chip-hours and dollars; how to distil a frontier model's behaviour into one you can afford to serve; and what an agent's instruction file is actually worth.

**4 chapters, written only · code in [`examples/06-january-2027/`](../examples/06-january-2027/)**

| # | Chapter | Video |
| --- | --- | --- |
| 48 | [Speculative decoding: fifteen guesses and one check](#ch48) | - |
| 49 | [What a training run costs: chip-hours, MFU and the $7.5M model](#ch49) | - |
| 50 | [Distillation: iterate on the big model, serve the small one](#ch50) | - |
| 51 | [Instruction files: what the agent reads before it starts](#ch51) | - |

---

<a id="ch48"></a>
## 48. Speculative decoding: fifteen guesses and one check

*A small draft model proposes the next tokens, the big model verifies them all in one pass, and the answer is unchanged. The speedup comes from one number, the acceptance length, and it shrinks to nothing as your batch grows.*

> **Code:** [`spec_decode.py`](../examples/06-january-2027/spec_decode.py)

Chapter 10 said latency is tokens per second plus queueing, and chapter 18 said serving a model is mostly a memory problem. Both point at the same wall: a decoder writes one token per forward pass, and every pass reads the whole model out of memory.

On 29 December 2026 OpenBMB published a second checkpoint for MiniCPM-o 5.5. Not another model: a draft. 389,235,457 parameters, five layers, fifteen draft tokens per forward pass, BF16, trained for six epochs on two million prompts with a cross-entropy, L1 and confidence objective. It reads the target's own hidden states at layers 3, 11, 19, 27 and 35, so its guesses are anchored to what the big model is actually thinking rather than to the raw tokens.

The target then checks all fifteen guesses in a single forward pass and keeps the prefix it agrees with. That is speculative decoding, and in January 2027 it arrives as a file you download next to the model rather than a trick you implement.

### Guessing is cheap, checking is free

The economics only work because of one property of a single-user decode step: it is memory-bound, not compute-bound.

At batch 1, a forward pass over sixteen positions costs almost exactly what a forward pass over one position costs, because the GPU spends the pass streaming weights and barely any time multiplying. You already paid for the weights. Checking fifteen more tokens is nearly free.

So a decode step becomes:

1. The draft writes `k` tokens, in one batched pass of its own, at a fraction of the target's cost.
2. The target runs one forward pass over those `k` tokens plus one more position.
3. Every draft token the target would have produced itself is accepted, in order, until the first disagreement. The target's own token at that position becomes the next output, so a step yields `accepted + 1` tokens.
4. Rejected tokens are thrown away and the next step starts from the accepted prefix.

Two things make this exact rather than approximate. The acceptance test compares the draft's distribution with the target's own, and the sampling correction keeps the final distribution identical to plain decoding. You are not trading quality for speed. You are trading compute for memory bandwidth.

### Acceptance length is the number that matters

The metric is **acceptance length**: completion tokens divided by verification steps. An acceptance length of 4 means each target pass, which used to produce one token, now produces four.

The DSpark card publishes acceptance length per workload, and the spread is the whole lesson:

| Workload | Acceptance length (no thinking) | Acceptance length (with thinking) |
| --- | --- | --- |
| Arena, general chat | 4.18 | 4.90 |
| HumanEval, code | 8.18 | 5.12 |
| MMMU, multimodal | 4.82 | 4.81 |
| MathVista | 5.77 | 5.64 |
| OCRBench | 4.86 | 6.07 |
| MM-Arena | 9.78 | 5.70 |
| LongBench, long context | 5.05 | 3.70 |
| GraphWalks | 5.16 | 5.01 |

Read the columns against each other:

- **Code is where drafts shine.** HumanEval at 8.18 means the next token after `def solve(nums):` is highly predictable, and a 389M model can guess a long way ahead. If your product writes code or structured text, this is the cheapest latency you will ever buy.
- **Open-ended chat is the floor.** Arena at 4.18 is still a 4x reduction in target passes, but it is the workload where the draft is least often right.
- **Thinking can hurt.** LongBench drops from 5.05 to 3.70 with thinking on, because a long reasoning chain is less predictable from a small model's vantage point. A draft tuned on short answers can slow down the workload you most wanted to speed up.

The number is a property of the workload and the draft together, not of the model. That is why the vendor's table is a starting point and your own traffic is the answer.

### The arithmetic of a speedup

Let `k` be the draft length, `AL` the acceptance length, and `c` the cost of one draft pass as a fraction of one target pass. One step costs `1 + c` target passes and yields `AL` tokens:

```
speedup = AL / (1 + k * c)
```

In the example that ships with this chapter, a 400M-parameter draft costs about 3% of a target pass at batch 1 (`c = 0.03`), so a step costs 1.03 target passes and yields 4.12 tokens: about 4x. On code at `AL = 8.18` the same setup is about 7.9x.

Break-even is `AL > 1 + k * c`. At `c = 0.03` and `k = 15`, any acceptance length above 1.03 wins, which every workload in the table clears. The draft's own size is what sets that bar. A draft the size of the target costs a full pass per step, so a step costs two target passes: break-even at 2.0, the speedup halves to about 2x, and you pay the target's memory bill twice. That is why the published artifact is 389M against a 35B model and not another 35B model. The guess has to be nearly free to be worth checking.

The practical consequence: a longer draft is only worth it while the draft is cheap. At batch 1 the draft is cheap, so `k = 15` is fine. Under load it is not, and the same table flips.

### Where the win disappears

Batching is the killer, and it is the number most benchmarks hide.

At batch 64, one target pass over sixteen positions costs about sixteen positions of compute. The "free check" is no longer free: you spend sixteen token-slots to verify fifteen guesses. Meanwhile the draft, run at the same batch, costs real compute of its own.

In the example that ships with this chapter, a 40 ms weight-read pass and 0.6 ms of per-token math put the crossover between batch 4 and batch 8. Below it, speculative decoding is worth 3x to 4x. Above batch 64 it is a 0.24x slowdown, which is to say a four-times-worse server, and the correct setting is off.

SPEED-Bench, published this year, measured the same shape on real engines: the optimal draft length shifts with the concurrency regime. At low batch the system is memory-bound and longer drafts pay. As the batch grows and the engine becomes compute-bound, the optimal draft length falls, and at high concurrency plain decoding wins.

So the honest statement is not "speculative decoding makes models faster". It is "speculative decoding converts spare memory bandwidth into latency, and a busy server has none to spare".

### What to measure on your own traffic

Four numbers, in this order:

1. **Acceptance length per workload**, not per model. Log accepted tokens and verification steps per request, then split by task type. One product line at 8 and another at 3.7 is a routing decision, not a bug.
2. **Decode tokens per second at your real batch.** A batch-1 benchmark oversells a draft by 3x to 4x. If your p50 concurrency is 40, run the comparison at 40.
3. **Time to first token, separately.** Speculative decoding does not help prefill. A long prompt's wait is untouched, so a chat UI that feels slow because of retrieval will not feel faster.
4. **Cost per thousand tokens.** Draft passes are real GPU time. A 4x speedup at the same price per GPU-hour is a 4x cost cut; a 1.2x speedup that costs a second model's memory may not be.

### Try it

`examples/06-january-2027/spec_decode.py` runs offline. It computes acceptance length from a per-position acceptance probability, prices one decode step against a plain decoder, and sweeps draft length and batch size. Drop the acceptance probability to 0.5 and watch the long drafts stop paying; raise the batch to 64 and watch every draft length lose to plain decoding; set the draft cost to a tenth of a target pass and watch break-even move.

### Check yourself

1. Why does checking fifteen tokens cost almost the same as checking one, and when does that stop being true?
2. Two teams report acceptance lengths of 8.2 and 4.2. What can you say about their workloads, and what can you not say?
3. Your draft speeds up a batch-1 benchmark by 3.5x and production shows no change. What is the first thing you check?
4. A reasoning model with a long chain of thought is your slowest path. Why might a draft tuned on short answers make it worse?

### Sources (checked 2 January 2027)

- OpenBMB, MiniCPM-o-5.5 VL-only DSpark model card (huggingface.co/openbmb/MiniCPM-o-5_5-VL-only-DSpark): 5 draft layers, 389,235,457 parameters, 15 draft tokens per forward pass, target hidden-state layers 3, 11, 19, 27 and 35, BF16, 2M training prompts for 6 epochs at 16,384 tokens with a cross-entropy, L1 and confidence objective, and the acceptance-length table by domain with and without thinking
- Abramovich et al., "SPEED-Bench: A Unified and Diverse Benchmark for Speculative Decoding", PMLR volume 306 (proceedings.mlr.press/v306/abramovich26a.html): conditional acceptance rate and acceptance length as the two metrics, and the shift in optimal draft length with batch size, where longer drafts pay at low concurrency and shorter drafts win once the engine is compute-bound
- The Deploy Log, week of 28 December 2026 to 3 January 2027 (deployedbyai.com/log/week/2026-W53/): the DSpark checkpoint published 29 December 2026
- Chapters 10, 18, 23 and 28 of this guide: tokens per second and queueing, memory arithmetic for serving, caching the prefill, and routing to a smaller model

---

<a id="ch49"></a>
## 49. What a training run costs: chip-hours, MFU and the $7.5M model

*River-1-Base is 2.66 trillion parameters trained on 15.42 trillion tokens by four people in about sixty days. Four numbers turn that sentence into a bill, and all four fit on a napkin.*

> **Code:** [`training_budget.py`](../examples/06-january-2027/training_budget.py)

On 31 December 2026 River AI released River-1-Base: 2.66 trillion total parameters, 52.8 billion active per token, a native million-token context, open weights on Hugging Face. The team was four people. The project ran about sixty days. The hardware was 2,304 Nvidia GB300s, and the company put the whole run at roughly 1.38 million GPU-hours, about $7.5 million at a $5.45 hourly market rate.

Those numbers are worth checking rather than admiring, because the arithmetic is short and it tells you what any lab is actually buying.

### One formula: six times the active parameters times the tokens

Training compute, in floating-point operations, is close to:

```
FLOPs = 6 * N * D
```

where `N` is the parameters that do work per token and `D` is the tokens trained on. The 6 is bookkeeping: two operations per parameter in the forward pass, four in the backward pass, for every token.

For a mixture-of-experts model, `N` is the **active** parameters, not the total. River-1-Base routes each token to 16 of its 1,536 experts per layer, so a token touches 52.8B of the 2.66T. The other experts sit on disk and in memory, but they do no arithmetic for that token, so they do not appear in this formula. River's own footnote uses exactly this count.

Run it:

```
6 * 52.8e9 * 15.42e12 = 4.88e24 FLOPs
```

which is the figure River publishes. Two lines of arithmetic and you have reproduced the headline compute of a frontier open-weight model. Chapter 18's memory arithmetic is the other half of the same picture: total parameters decide whether the model fits, active parameters decide what it costs to run.

### MFU: how much of the chip you actually used

A GB300's dense BF16 peak is about 2.5 PFLOP/s. Nobody sustains peak. **Model FLOPs utilization** is the fraction of that peak your run actually turned into arithmetic, and it is the single number that separates a competent training stack from an expensive one.

River reports 57.3% MFU for the main 16K-context stage, against published 38 to 43% for Llama 3.1 405B on H100s, 35% for DeepSeek-V3 on H800s, and 21 to 24% for Marin Mochi on GB200s. At 57.3%, each chip turns 1.43 PFLOP/s of useful arithmetic.

Divide the FLOPs by that and you get chip time:

```
4.88e24 / (1.43e15 * 3600) = about 950,000 GPU-hours
```

The published bill is 1.38 million. The difference is not a rounding error and it is the most useful thing in this chapter: the 57.3% is one stage, and the bill is every stage. The 262K-context stage ran at 52.3%. The final million-token cooldown, the architecture ablations, the failed runs and the restarts all consumed chip time without adding to the headline number. Across the whole bill, the run sustained about 983 TFLOPS per chip, roughly 39% of peak.

That gap is normal, and it is why a training budget built from the headline MFU is always short.

### Goodput, and the calendar

MFU says how fast a step runs. **Goodput** says how much of the wall clock produced usable steps. River reports 97.7% median rolling 24-hour goodput at steady state, 99.7% at peak, and 89.7% across all stages including live kernel upgrades and the neuron-revival interventions.

For a sixty-day project, 90% goodput instead of 97% is several extra days of paying for 2,304 GPUs. That is why the systems work in a frontier training report is about restarts, snapshot reloads (22.3 TB in about 500 ms from a buddy rack) and collective libraries, and not only about the model.

The other calendar fact: 1.38 million GPU-hours across 2,304 chips is 599 hours of full-fleet time, about 25 days. The project took about 60. Most of the calendar was not the main run, and the same is true of every lab that reports a training duration. When you read "trained in X days", ask what fraction of the fleet was busy.

### From FLOPs to dollars

| Quantity | Value |
| --- | --- |
| Active parameters | 52.8B |
| Training tokens | 15.42T |
| FLOPs (6ND) | 4.88e24 |
| MFU, 16K stage | 57.3% |
| GPU-hours billed | about 1.38M |
| Price per GPU-hour | $5.45 |
| Total | about $7.5M |
| Cost per million training tokens | about $0.49 |

That last row is the one to carry around. Training cost, spread over the tokens the run consumed, is roughly half a dollar per million tokens. River-1-Base is listed on OpenRouter at $1 per million input tokens and $5 per million output tokens.

So the pretraining cost of the model, per token of data it read, is smaller than what it charges you per token of text it writes. The expensive part of a model's life is not the training run. It is the inference, repeated for every user, every day, forever. That is the economic reason chapter 28's routing and chapter 23's caching matter more than they look.

### Tokens per parameter, from 20 to 500

`D / N` is the other ratio in the formula, and it moved a long way.

Chinchilla's result in 2022 was that model size and training tokens should scale together, and its 70B model was trained on 1.4 trillion tokens: 20 tokens per parameter. River-1-Base is at 292. Kimi K3.1 Pro and Amazon Ergo are estimated around 500 in River's comparison table.

More tokens per parameter means more compute for the same size model, and it buys lower loss and better downstream behaviour: River's 292-token run beats DeepSeek-V4 Pro Base trained on 33 trillion tokens, roughly twice the compute. The trade is not free. It is only worth it because inference is the recurring cost: you spend once at training time to get a model that is cheaper or better every time it answers.

If you are choosing a model to fine-tune, the same logic applies at your scale. Chapter 6 has the decision; this chapter supplies the arithmetic behind it.

### What the number leaves out

- **Data.** Curation, filtering, licensing and the humans who built the pipeline. River's run is 15.42 trillion tokens; nothing in the $7.5M says where they came from.
- **Post-training.** River ships base weights. Instruction tuning, preference optimisation and RL are separate budgets, and they are where most of a product's behaviour comes from.
- **Evaluation.** The zero-contamination eval set, the ablations and the failed runs that produced the architecture.
- **The price assumption.** $5.45 per GB300-hour for 2,304 chips over weeks is a market rate, not a universal one. Owned hardware, a national lab and a spot market produce three different bills for identical FLOPs.

### If you will never train a model

Four things transfer:

1. **Active parameters are your serving bill.** Total parameters are a capacity claim; active parameters are the number that decides tokens per second and memory per replica.
2. **MFU and goodput are the two questions for any infrastructure vendor.** Not "how many GPUs", but "what utilization did you sustain, and what fraction of wall clock was useful".
3. **Cost per token, training and serving, is the only comparison that survives.** A model that is cheaper per million tokens but needs five times the output tokens is the more expensive one, which is chapter 44's lesson in a different unit.
4. **A base model is not a product.** The checkpoint is the starting line. Everything a user experiences comes after it.

### Try it

`examples/06-january-2027/training_budget.py` runs offline. It computes FLOPs, chip-hours, wall-clock days and the dollar bill for a configuration, prints cost per million training tokens and tokens per parameter, compares the published River-1-Base bill against the ideal-MFU estimate, and solves for the MFU a fixed budget would require. Halve the MFU and watch the bill double; set the budget to $1M and see what utilization that demands; run the same configuration on eight GPUs and see how many years it takes.

### Check yourself

1. Why does the formula use active parameters for a mixture-of-experts model, and what does the total parameter count buy instead?
2. A run reports 57% MFU, and its own GPU-hour count implies 39%. Name two reasons the two can both be honest.
3. What does 292 tokens per parameter buy that 20 does not, and what does it cost?
4. Training costs about $0.49 per million tokens and serving is priced at $1 to $5 per million. Why is that gap the whole business model?

### Sources (checked 2 January 2027)

- River AI, "Introducing River-1-Base: Beyond Frontier Efficiency", 31 December 2026 (river.ai/river-1-base): 2.66T total and 52.8B active parameters at 50.4x sparsity with 1,536 experts per layer and top-16 routing, 15.42T tokens at 292 tokens per parameter, 4.88e24 FLOPs on the 6 x active x tokens convention, 57.3% sustained BF16-equivalent MFU and 57.7% peak against a 2.5 PFLOP/s dense peak per GB300, 52.3% MFU on the 262K stage, 97.7% median 24-hour goodput, about 1.38M GB300 GPU-hours at roughly $7.5M and a $5.45 hourly market rate, 2,304 GPUs, a four-person team over about 60 days, and the comparison table of tokens per parameter and MFU for Llama 3.1 405B, DeepSeek-V3, DeepSeek-V4 Pro, Kimi K3.1 Pro, Inkling-2-Small and Marin Mochi
- Matthias Bastian, The Decoder, 1 January 2027 (the-decoder.com): the 2.66T parameters, 52.8B active, million-token context, four people, 2,304 GB300s, a training software rewrite in Rust, the project start about 60 days before the announcement, and CEO Igor Babuschkin's statement of under $8 million in hardware
- The Deploy Log, week of 28 December 2026 to 3 January 2027 (deployedbyai.com/log/week/2026-W53/): River-1-Base on OpenRouter at $1 and $5 per million input and output tokens
- Hoffmann et al., "Training Compute-Optimal Large Language Models" (papers.nips.cc/paper/2022): the equal scaling of model size and tokens, and Chinchilla's 70B parameters on 1.4T tokens
- Chapters 6, 18, 23, 28 and 44 of this guide: fine-tuning decisions, memory arithmetic for serving, caching, routing, and output tokens as the bill

---

<a id="ch50"></a>
## 50. Distillation: iterate on the big model, serve the small one

*A frontier model is a good place to work out what you want and a bad place to run it. Record the decisions it makes on real traffic, train a small model on those, and check the result against the teacher's own inconsistency rather than against your hopes.*

> **Code:** [`distill_budget.py`](../examples/06-january-2027/distill_budget.py)

Chapter 28 routed between models by price and capability. Chapter 6 said fine-tuning teaches behaviour rather than facts. This chapter is where those two meet: you pick the behaviour on a large model, then move it to a small one so the behaviour gets cheap enough to run on every request.

Two papers from this winter make the case with numbers.

### The two-phase lifecycle

The first, "Iterate on an LLM, Serve on an SLM", describes a pattern that most teams arrive at by accident and rarely do deliberately:

1. **Iterate in prompt space on a frontier model, against live traffic.** Every request and every answer is recorded.
2. **When the behaviour stops changing, distil the recorded behaviour** into a small model with supervised fine-tuning.

The ordering matters. Distilling a prompt you have not tuned copies your mistakes at scale. Distilling recorded production traffic copies the decisions you actually shipped, including the input distribution your users actually send, which synthetic data never quite matches.

Their worked case is a scheduling agent for home-care agencies: one yes/no safety decision per caregiver-shift pair, on GPT-5.4-nano, with a LoRA-tuned Qwen3-8B as the student.

### The teacher's noise floor

Before the student's score means anything, you need the teacher's own repeatability. Re-run the teacher on its own recorded prompts and it agreed with itself 72.7% of the time.

That number is the ceiling on what a student can learn from single samples. A student trained on one answer per prompt is being taught a noisy label, and no amount of training removes the noise. It also reframes the comparison: a student that agrees with the recorded decisions 91.3% of the time is not 91.3% as good as a perfect teacher. It is more consistent than the teacher it learned from.

| Measurement | Teacher floor | Base 8B, zero-shot | Tuned 4B | Tuned 8B |
| --- | --- | --- | --- | --- |
| Agreement with recorded decisions | 0.727 | 0.774 | 0.863 | 0.913 |
| Malformed outputs | 0 | 203 (23%) | 106 (12%) | 0 |
| False reject rate, on decisions the team approved | 0.305 | 0.236 | 0.091 | 0.011 |
| False approve rate, on decisions the team rejected | 0.218 | 0.208 | 0.231 | 0.232 |

Read the last two rows as a business table, not a model table. A false reject sends a shift to a human scheduler; a false approve sends a caregiver somewhere they should not go. The tuned 8B cut false rejects from 30.5% to 1.1% while holding false approves roughly level. The base model was already "77% agreement", which sounds fine and would have been the wrong thing to ship.

When the student and the recorded decisions disagreed, a blinded professional scheduler sided with the student 48 times and with the recording 29 times. The recording is not ground truth either. It is one teacher's answer, on one day.

### What the small model buys

The paper reports roughly 5 to 40 times cheaper inference for small models on narrow, repetitive subtasks, and about 2.5 times lower median latency for the tuned 8B in their deployment.

Those ranges are wide because the win depends on how narrow the task is. A decision that needs a paragraph of context and a yes/no answer is the best case: short output, fixed input shape, no long reasoning chain. A task that needs the model to explore gets much less.

The honest way to state it: distillation moves a task from "cost scales with how smart the model is" to "cost scales with how many decisions you make".

### The bill, in both directions

Three costs, and only one of them is usually counted:

- **Labels.** Running the teacher over recorded traffic. In the paper's case, 11,600 decisions. At an illustrative $1 per million input tokens and $5 per million output tokens, with about 1,800 input and 120 output tokens per decision, that is under $30.
- **Training.** A LoRA run on a few thousand examples is hours on one GPU, not a cluster.
- **Evaluation.** The one that decides whether you ship, and the one teams skip. You need enough labelled cases to separate 0.91 from 0.86, and the teacher's own noise floor to compare against.

Against that, the saving is per request, forever. The break-even is usually a few days of traffic, which is why the pattern spread.

### Distillation also repairs what quantization breaks

The second paper is a different use of the same tool. Quantizing a model to INT4 is supposed to make it cheaper, but it can also change how much it writes: more tokens per solved problem can eat the saving. A rank-16 adapter distilled from the BF16 original, trained for about twelve minutes on one RTX 4090 over 512 self-generated reasoning traces, restored token-cost parity on GSM8K (paired cost ratio 1.011, inside a plus or minus 5% equivalence band) at half a point of pass@1.

The paper is careful about its boundaries, and so should you be: the recipe did not reproduce on MATH-500, a second model family served as a negative control, and one family needed the stop-token term rather than distillation alone. "Distillation repairs quantization" is not the claim. "Distillation repairs a specific inflation, on a specific workload, measured against a specific baseline" is.

### What distillation will not do

- **It does not add knowledge.** The student learns the teacher's behaviour on the distribution you recorded. Ask it something outside that distribution and you get a confident small model with no idea.
- **It does not beat the noise floor.** If the teacher is inconsistent on your inputs, the student inherits the inconsistency in a form you can no longer debug by reading a prompt.
- **It does not stay correct when traffic shifts.** Chapter 34's drift monitoring applies with more force here: a distilled model has no prompt to adjust, only weights that were right for last quarter's inputs.
- **It does not remove the big model.** You still need it for the long tail, which is chapter 28's routing problem, and for re-labelling when the behaviour changes.

### Try it

`examples/06-january-2027/distill_budget.py` runs offline. It prices the teacher labels for a set of recorded decisions, prices training and evaluation, computes the monthly saving and the break-even, and puts Wilson bounds on the agreement rates so you can see whether 0.913 over 880 cases is really better than a 0.727 teacher. Change the decision volume and watch the break-even move; shrink the eval set and watch the intervals overlap.

### Check yourself

1. Why distil recorded production traffic instead of synthetic examples generated from your prompt?
2. The teacher agrees with itself 72.7% of the time. What does a student at 91.3% agreement tell you, and what does it not tell you?
3. Which of the three costs is most often skipped, and what does skipping it let you ship?
4. Your distilled model is 0.3 points worse on the eval set and 8 times cheaper. What else do you need before you switch traffic?

### Sources (checked 2 January 2027)

- "Iterate on an LLM, Serve on an SLM" (arxiv.org/abs/2610.14576, October 2026): the two-phase prompt-then-distil lifecycle, 5 to 40 times cheaper inference for small models on narrow subtasks, the LoRA-tuned Qwen3-8B on 11.6k recorded decisions at 0.913 agreement, the teacher's 72.7% self-agreement on a 150-case subsample, the malformed-output and false-approve/false-reject table, the blinded scheduler preferring the student 48 to 29, and roughly 2.5 times lower median latency
- "Inflation-Aware Quantization: Restoring INT4 Reasoning Token-Cost Parity with Distillation" (zenodo.org/records/22734565, September 2026): the rank-16 adapter distilled from the BF16 teacher in about twelve minutes on one RTX 4090, GSM8K paired cost ratio 1.011 within a plus or minus 5% equivalence band, a half-point pass@1 difference, and the stated boundaries including MATH-500 and the negative-control family
- Chapters 6, 28 and 34 of this guide: fine-tuning, routing and fallbacks, and drift monitoring

---

<a id="ch51"></a>
## 51. Instruction files: what the agent reads before it starts

*One developer ran 72 agent tasks with instruction files of 0, 12, 40 and 200 lines. With no file the agents followed under half the rules; with any file they followed all of them; and the 200-line file cost 41 to 50% more per task. What that says about the file you keep adding to.*

> **Code:** [`instruction_file.py`](../examples/06-january-2027/instruction_file.py)

Chapter 16 covered reviewing code an agent wrote. Chapter 19 covered what goes in the context window. This chapter is about the smallest, most neglected input to both: the file at the root of your repository that tells the agent how your project works. `AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, whatever your tool calls it.

On 1 January 2027 a developer published an experiment worth more than most of the advice written about these files. He built a small Python package with twelve conventions no model could guess: money as integer cents in a `Money` type, a clock module instead of `datetime.now()`, soft deletes, integer basis points for rates. Then he ran a real agent (`claude -p`, Claude Code 2.1.302) on three tasks, twice each, on two models, against six versions of the rules file: none, 12 lines, 40 lines, and 200 lines with the key rules at the top, in the middle and at the end.

72 scored runs. Total cost, $1.96.

### What the file is worth

| Version | Runs passing every check |
| --- | --- |
| No file | 0 of 12 |
| 12 lines | 12 of 12 |
| 40 lines | 12 of 12 |
| 200 lines, rules at top | 12 of 12 |
| 200 lines, rules in the middle | 12 of 12 |
| 200 lines, rules at the end | 12 of 12 |

Without a file, both models followed less than half the rules: 46% for Sonnet, 43% for Haiku. The misses were not random. Every run without a file found `Money.apply_rate()` on its own and then assumed `rate` was a percentage from 0 to 100, when the API sends 1250 for 12.5%. Three of four called `store.delete()`, which exists, works, and is the one thing the team says never to do.

That is the failure mode the file fixes: not ignorance of the code, but a reasonable guess about a convention the code does not state.

### What length costs

Length did not hurt compliance in these runs. It cost money:

| | 12 lines | 40 lines | 200 lines |
| --- | --- | --- | --- |
| Sonnet input tokens per run | 31,076 | 37,354 (+20%) | 51,530 (+66%) |
| Sonnet cost per run | $0.043 | $0.044 (+2%) | $0.061 (+41%) |
| Haiku input tokens per run | 32,216 | 40,463 (+26%) | 56,723 (+76%) |
| Haiku cost per run | $0.0031 | $0.0034 (+12%) | $0.0046 (+50%) |

A 1,900-word file added about 20,000 input tokens to every run, because the file is not read once: it is in context on every turn, and these runs took 10 to 13 turns. Prompt caching softened the bill (cost grew less than tokens) without making it free.

At $0.02 a run, that is noise. For a team running agents all day, 41 to 50% on every task for rules that changed nothing is a real line item. And the cost is the visible part.

### The quiet failure

In 36 runs with the 200-line file, the agent touched no file outside the package, but one run also skipped the changelog entry, which no check covered. The rules the test checked were followed. The rules nobody checked, the author cannot vouch for.

That is the property that makes long instruction files risky: a rule that is not tested is indistinguishable from a rule that is ignored. The file reads as a specification and behaves as a suggestion.

### Cutting the file with a run that has none

The most useful column in the experiment is "no file". Whatever the agent gets right on its own is a rule you can delete:

1. **Cut what the code already shows.** `clock.now()` was found 8 times out of 8 without any file. A module with the right name is its own documentation.
2. **Cut the defaults.** "Standard library only" was followed 12 of 12 times with no file. Modern models do not add dependencies to a small package unless asked.
3. **Move process rules out.** Git conventions, PR templates, deploy windows. They cost tokens on every turn and did not change what the agent did. They belong in the place a human would look.
4. **Keep the dangerous rules first anyway.** Position made no difference at 200 lines in this test, but the author still puts the rules that cause damage first, for the humans reading the file.

### Give the file an owner and a test

The same week, another developer audited the nine instruction files steering agents across his repository. None of them listed an owner.

Two practices follow, and neither is expensive:

- **Every rule gets a check or a deletion.** If a rule matters, there is a test, a lint rule or a fixture that fails when it is broken. If it cannot be checked, it is a note, and notes go in a document the agent reads when relevant.
- **The file gets a review like code.** An owner, a diff, a reason for each line. It is the highest-leverage file in the repository per byte, and usually the only one nobody reviews.

And treat any measured compliance number honestly. 36 runs at 100% cannot rule out a failure rate near 8% per run (the rule of three). The experiment is a strong signal, not a guarantee, which is exactly why the checks belong in CI rather than in your confidence.

### Try it

`examples/06-january-2027/instruction_file.py` runs offline. It loads a rules file, estimates its token cost per turn and per run at a given turn count and price, compares three file lengths the way the experiment did, scores a set of recorded runs per rule with Wilson bounds, and flags every rule that has no check attached. Delete a rule that the code enforces and watch the token bill fall; remove a check and watch the rule move into the unverified column.

### Check yourself

1. Why does a 1,900-word file cost 20,000 input tokens a run rather than 2,500?
2. The agent followed every tested rule at 200 lines and skipped an untested one. What do you change first?
3. Which three kinds of rule can usually be deleted, and what do you replace them with?
4. Your file has been growing for a year. What is the cheapest experiment that tells you what to cut?

### Sources (checked 2 January 2027)

- "Does a Longer AGENTS.md Help? I Tested 0, 12, 40 and 200 Lines", HackerNoon, 1 January 2027 (hackernoon.com/does-a-longer-agentsmd-help-i-tested-0-12-40-and-200-lines): 6 versions, 3 tasks, 2 runs, 2 models, 72 scored runs at $1.96 total on Claude Code 2.1.302 with claude-sonnet-5-5 and claude-haiku-5-5, the pass table, 46% and 43% rule compliance with no file, the token and cost table at 12, 40 and 200 lines, the changelog rule that was skipped, the rule-of-three caveat on 36 runs, and the cutting advice; raw runs at github.com/turman17/agents-md-length-experiment
- "Developer audits nine prompt files in his repo", Dev.to, January 2027, as summarised in the AI News Recap for week 53 of 2026 (dailyai.report/week/2026-W53): nine instruction files steering agents across one repository, none with an owner field, and the author's report that the AGENTS.md files were violated most often
- Chapters 16 and 19 of this guide: reviewing AI-written code, and context engineering

---

Back to the [index](README.md).
