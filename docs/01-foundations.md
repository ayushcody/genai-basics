# Part 1 · Foundations

The seven chapters here build the mental model everything else rests on: how a model turns tokens into text, how to ask it for what you want, how to ground it in your own documents, how to give it tools, how to tell whether the result is any good, and when fine-tuning is the right answer instead of prompting. Read them in order the first time; each one leans on the one before. Chapter 7 is the glossary you will come back to.

**7 chapters, each with a video (13 min of video) · code in [`examples/01-foundations/`](../examples/01-foundations/)**

| # | Chapter | Video |
| --- | --- | --- |
| 1 | [Foundations: what Generative AI is and how LLMs work](#ch01) | [2:04](../videos/ch01/ch01-foundations.mp4) |
| 2 | [Prompt engineering: getting useful output reliably](#ch02) | [1:24](../videos/ch02/ch02-prompting.mp4) |
| 3 | [RAG: connecting models to your own data](#ch03) | [2:11](../videos/ch03/ch03-rag.mp4) |
| 4 | [Agents and tools: from chatbot to system](#ch04) | [2:00](../videos/ch04/ch04-agents.mp4) |
| 5 | [Evaluation and safety: knowing whether it works](#ch05) | [1:30](../videos/ch05/ch05-evaluation-and-safety.mp4) |
| 6 | [Fine-tuning: teaching the model new behavior](#ch06) | [1:39](../videos/ch06/ch06-fine-tuning.mp4) |
| 7 | [Glossary and further resources](#ch07) | [1:44](../videos/ch07/GenAI_Basics_Ch07_Glossary_and_Resources.mp4) |

---

<a id="ch01"></a>
## 1. Foundations: what Generative AI is and how LLMs work

*Generative vs. predictive models, how an LLM generates text, tokens and context windows, temperature, and embeddings as numbers.*

> **Video:** [chapter 1, 2:04](../videos/ch01/ch01-foundations.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p1/ch01) · **Code:** [`basic_chat.py`](../examples/01-foundations/basic_chat.py)

### Generative vs. predictive models

Traditional machine learning models mostly *predict*: they take an input and return a label, a number, or a score. Spam filters, recommenders, and fraud detectors work this way.

Generative models *produce* new content: text, images, audio, video, or code. A large language model (LLM) is a generative model trained on text. Products like ChatGPT, Gemini, and Claude are applications built on LLMs (the GPT, Gemini, and Claude model families); Llama, Mistral, and Gemma are open-weight model families you can run yourself.

The key shift: one generative model can do many tasks (summarize, translate, write code, answer questions) without being trained separately for each one. You steer it with instructions instead of retraining it.

### How an LLM generates text

A text-generating LLM is autoregressive: given some text, it predicts the next token, and everything else comes from repeating that step.

1. Your input is split into **tokens**, small chunks of text. In English, one token is roughly 4 characters or three quarters of a word. "Unbelievable" might be three tokens.
2. The model assigns a probability to every possible next token.
3. One token is sampled from those probabilities and appended.
4. The new text becomes the input, and the loop repeats until the model produces a stop token or hits a limit.

That is the whole mechanism. There is no database lookup and no fact store inside the model. This explains both the power and the main weakness of LLMs: they produce *plausible* text, and plausible text is not guaranteed to be true. A wrong answer stated fluently is a **hallucination**.

### Tokens, context windows, and cost

- **Token limits.** Every model has a **context window**: the maximum number of tokens it can consider at once (your input plus its output). Modern models range from thousands to over a million tokens.
- **Pricing.** APIs charge per token, usually with different rates for input and output. Long prompts and long answers both cost money.
- **Truncation.** If a conversation exceeds the context window, the oldest content must be dropped, summarized, or retrieved on demand (see the RAG chapter).

### Temperature and sampling

When the model picks the next token, it does not have to pick the most likely one. **Temperature** controls how adventurous the sampling is:

- Low temperature (close to 0): sampling concentrates on the most likely tokens, so output tends to be more predictable. It does not make answers more factual, and exact repeatability is not guaranteed.
- High temperature (close to 1 or above): flatter probabilities, more variety and surprise.

Not every model accepts a temperature setting; check the model's docs before relying on it. Related settings like **top-p** (nucleus sampling) restrict sampling to the smallest set of tokens whose combined probability reaches p. In practice, avoid tuning temperature and top-p at the same time.

### What the model knows

An LLM's training happens in stages:

1. **Pretraining.** Next-token prediction over a huge text corpus. This is where language ability and general knowledge come from. It is also where the **knowledge cutoff** comes from: the model cannot be relied on for events after its training data ends, even if later fine-tuning added scattered newer facts.
2. **Instruction tuning / fine-tuning.** Extra training on instruction-and-answer examples so the model follows requests instead of just continuing text.
3. **Preference tuning (e.g. RLHF).** Training on human preference rankings so answers are more helpful and safer.

Consequences to remember:

- The model does not know today's date, your files, or your company data unless you put that information in the prompt.
- **Fine-tuning** (extra training on your examples) changes style and behavior. It is a slow, expensive way to add facts; RAG is usually the better tool for facts.

### Embeddings: text as numbers

An **embedding** is a vector (a list of numbers) that represents a piece of text. Texts with similar meaning get similar vectors, so you can measure semantic similarity with simple math (cosine similarity) instead of keyword matching.

Embeddings power:

- Semantic search ("find documents about X" even when they use different words)
- Retrieval for RAG (chapter 3)
- Clustering, deduplication, and recommendation

Embedding models are separate from generation models: you send text in, you get a vector out, and you store vectors in a vector database.

### Key terms

| Term | Meaning |
| --- | --- |
| Token | Small chunk of text the model reads and writes |
| Context window | Maximum tokens the model can consider at once |
| Temperature | Controls randomness of token sampling |
| Hallucination | Fluent, confident, wrong output |
| Knowledge cutoff | End date of the model's training data |
| Fine-tuning | Extra training on your examples to change behavior |
| Embedding | Vector representation of text for similarity |
| Inference | Running the model to get output (as opposed to training) |

### Common mistakes

- Treating the model as a search engine that knows current facts. It does not; give it the facts or use RAG.
- Assuming a confident tone means correctness. Confidence is style, not evidence.
- Ignoring token limits until long documents silently truncate.

---

<a id="ch02"></a>
## 2. Prompt engineering: getting useful output reliably

*The anatomy of a good prompt, core techniques, a before-and-after example, and an iteration loop that works.*

> **Video:** [chapter 2, 1:24](../videos/ch02/ch02-prompting.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p1/ch02) · **Code:** [`basic_chat.py`](../examples/01-foundations/basic_chat.py) · **Code:** [`structured_output.py`](../examples/01-foundations/structured_output.py)

A prompt is the entire input you give the model. Prompt engineering is structuring that input so the model does what you want the first time, more often. It is the cheapest lever you have: no training, no infrastructure, just better instructions.

### Anatomy of a good prompt

Most useful prompts have some of these parts:

1. **System instructions**: the role, rules, and constraints that apply to every reply ("You are a careful assistant. Answer only from the provided document. If the answer is not in the document, say so.")
2. **Context**: the data the model needs (a document, a user profile, retrieved chunks)
3. **Task**: the specific thing to do, stated as a verb ("Summarize in three bullet points")
4. **Format**: the shape of the output ("Return JSON with keys `name`, `date`, `amount`")
5. **Examples**: one or more input-output pairs showing exactly what you want

You rarely need all five, but a vague task with no format often produces bad output.

### Core techniques

#### Zero-shot vs. few-shot

- **Zero-shot**: you ask directly, no examples. Works well for common tasks on capable models.
- **Few-shot**: you include examples of input and desired output. Use it when the output style or format is unusual, or when zero-shot results drift.

#### Delimiters and structure

Wrap variable content in clear markers so the model can tell instructions from data:

```
Summarize the article below in 2 sentences.

<article>
...text here...
</article>
```

This reduces confusion between your instructions and the data, but delimiters are not a security boundary: a determined injection can still override them. Chapter 5 covers stronger defenses.

#### Ask for reasoning before the answer

For multi-step problems, one option is asking the model to reason step by step before giving a final answer (chain-of-thought prompting, Wei et al. 2022). Whether it helps depends on the task and the model: many current models reason internally or offer a reasoning mode, where explicit step-by-step instructions add little. Treat it as an experiment, not a rule: try it on your own task and model, and keep it only if your tests show it helps. You can also ask for a short rationale field before the final field in structured output, which gives the model room to "think" while keeping the output parseable.

#### Structured output

For anything consumed by code, request strict JSON and validate it in your program. Many APIs offer a JSON mode or schema enforcement. Never parse free text with regex when you could have asked for JSON.

### A before-and-after example

Vague:

> Tell me about this error.

Better:

> You are a Python debugging assistant. The traceback below comes from a Flask app running Python 3.11.
>
> 1. State the root cause in one sentence.
> 2. Show the minimal fix as a code block.
> 3. Name one way to prevent it.
>
> <traceback>
> ...
> </traceback>

The second version fixes the role, the context, the task, and the format, so the output is predictable enough to use.

### An iteration loop that works

1. Write the simplest prompt that could work.
2. Run it on 3 to 5 realistic inputs, including one awkward one.
3. Find the failure pattern (wrong format, missed instruction, invented facts).
4. Fix exactly that: add a constraint, an example, or a format requirement.
5. Repeat. Keep the prompt versions so you can compare.

Treat prompts like code: version them, test them, and review changes. Chapter 5 covers how to test prompts systematically.

### Common failure modes

- **Vague task**: "make this better" gives unpredictable results. Name the improvement.
- **Missing context**: the model cannot read your files, your ticket system, or your mind. Paste the relevant data in.
- **No output format**: you get prose when you needed a table or JSON.
- **Overstuffed prompt**: pages of irrelevant text bury the instruction. Keep context focused; retrieve only what matters (RAG, next chapter).
- **Fighting the model with negatives**: "do not use jargon" works worse than showing the plain style you want in an example.

---

<a id="ch03"></a>
## 3. RAG: connecting models to your own data

*The retrieval pipeline, why chunking matters, retrieval quality knobs, failure modes, and RAG vs. fine-tuning.*

> **Video:** [chapter 3, 2:11](../videos/ch03/ch03-rag.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p1/ch03) · **Code:** [`simple_rag.py`](../examples/01-foundations/simple_rag.py)

### The problem RAG solves

An LLM only knows its training data. It does not know your company wiki, your college notes, or last week's policy update, and it will confidently invent answers about them. Retraining is slow and expensive.

**Retrieval-Augmented Generation (RAG)** fixes this at inference time: find the relevant pieces of your data, put them into the prompt, and ask the model to answer from them. The model stays the same; you change what it sees.

### The pipeline

```
Documents -> chunk -> embed -> store in vector DB
Question  -> embed -> search vector DB -> top-k chunks
Chunks + question -> prompt -> LLM -> grounded answer
```

1. **Ingest.** Collect source documents (PDFs, web pages, notes, tickets).
2. **Chunk.** Split them into passages small enough to embed and quote, typically a few hundred tokens, often with some overlap so ideas are not cut in half.
3. **Embed.** Run each chunk through an embedding model to get a vector.
4. **Store.** Save vectors plus the original text and metadata (source, page, date) in a vector database: FAISS or pgvector for libraries you run yourself, Chroma (open source: run it locally, self-host it, or use its cloud service), or managed services like Pinecone and Weaviate Cloud.
5. **Retrieve.** Embed the user's question and find the top-k most similar chunks.
6. **Augment.** Insert the chunks into the prompt with an instruction like "Answer using only the context below."
7. **Generate.** The model writes an answer grounded in the retrieved text.

### Chunking matters more than you think

Retrieval quality is mostly decided before the question is ever asked.

- Too large: chunks dilute the relevant sentence with noise and waste context.
- Too small: chunks lose the surrounding meaning and retrieve out of context.
- Structure-aware splitting (by heading, section, or paragraph) beats splitting every N characters.
- Keep metadata with every chunk so answers can cite sources and stale documents can be filtered out.

### Retrieval quality knobs

- **Top-k**: how many chunks to retrieve. More chunks give coverage but add noise and cost. Start with 3 to 5.
- **Hybrid search**: combine vector similarity with keyword (BM25) search; vectors miss exact terms like part numbers and names.
- **Reranking**: after an initial retrieval, a second model reorders the candidates by relevance. Cheap accuracy gain.
- **Query rewriting**: rephrase the user's question into a better search query before embedding it, especially for follow-up questions that refer to earlier conversation.

### Failure modes

- **Nothing relevant retrieved**: the model either hallucinates or should say "I do not know." Instruct it explicitly to admit missing context.
- **Wrong chunks retrieved**: embedding similarity is not relevance. Check retrieval separately from generation (see chapter 5).
- **Context stuffing**: dumping 20 chunks into the prompt buries the answer. Retrieve less, rerank, and trim.
- **Stale data**: retrieval happily returns outdated documents. Track document dates and re-embed on changes.

### RAG vs. fine-tuning

| Goal | Better tool |
| --- | --- |
| Add or update facts and knowledge | RAG |
| Give access to private or current data | RAG |
| Change style, tone, or output format | Fine-tuning |
| Teach a specialized vocabulary or task pattern | Fine-tuning |
| Cite sources in answers | RAG |

Many production systems use both: fine-tune for behavior, RAG for knowledge.

### Try it

[examples/01-foundations/simple_rag.py](../../examples/01-foundations/simple_rag.py) implements this whole pipeline in about 60 lines with no vector database, so you can see every step.

---

<a id="ch04"></a>
## 4. Agents and tools: from chatbot to system

*From chatbot to system: the agent loop, function calling, why agents fail, guardrails and multi-agent setups.*

> **Video:** [chapter 4, 2:00](../videos/ch04/ch04-agents.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p1/ch04) · **Code:** [`tool_agent.py`](../examples/01-foundations/tool_agent.py)

### From answering to doing

A chatbot answers. An **agent** acts: it can call tools, look things up, write to systems, and chain several steps toward a goal. "Book the cheapest flight tomorrow morning and add it to my calendar" needs search, comparison, a booking action, and a calendar write. No single prompt does that; a loop does.

### The agent loop

The core pattern is a cycle:

1. **Think**: the model decides what to do next, given the goal and what it knows.
2. **Act**: it calls a tool (search, database, API, calculator, email).
3. **Observe**: the tool result comes back into the context.
4. Repeat until the goal is done or the model gives up.

This is often called the ReAct pattern (reason + act). The model never executes anything itself; your code runs the tools and feeds results back.

### Function calling

Modern APIs support **function calling** (tool use): you describe available functions with names, descriptions, and JSON schemas for their arguments. The model replies with a structured request like `{"name": "search_flights", "arguments": {"date": "2026-11-17"}}` instead of free text. Your code validates and executes it, then returns the result.

Write tool descriptions the way you would write API docs for a new teammate: what it does, when to use it, what each argument means, and what it returns. When tool use misbehaves, vague descriptions are one of the first things to check.

### What makes agents fail

- **Ambiguous stopping**: without a clear definition of "done", agents loop or stop early.
- **Tool errors swallowed**: if a tool fails and the agent is not told clearly, it hallucinates success.
- **Compounding errors**: each step is mostly right, and ten steps later the result is wrong. Validate intermediate state, not just the final output.
- **Too many tools**: twenty overlapping tools confuse selection. Start with a few well-described ones.

### Guardrails are not optional

An agent can take real actions, so scope its power:

- Give each tool the minimum access it needs (read-only where possible).
- Validate every argument the model produces against your own rules, not just the JSON schema.
- Require human approval for irreversible or expensive actions: payments, deletions, sending messages.
- Log every tool call with inputs and outputs so you can replay and debug runs. Redact secrets and personal data and restrict access to the logs, because tool payloads can carry sensitive data.
- Set hard limits: maximum steps, maximum cost, timeouts.

### Multi-agent setups

Complex systems sometimes split work across specialized agents (a planner, a researcher, a writer, a reviewer) that pass results between them. This can help when one context window or one role gets overloaded, but it adds coordination overhead and new failure modes. Start with one agent and a few tools; add agents only when a single loop clearly cannot carry the task.

### Frameworks

You can write the loop yourself in a hundred lines, and doing so once is the best way to understand it. Frameworks add structure when you need it: LangChain and LlamaIndex for orchestration and retrieval, the OpenAI Agents SDK and Google's Agent Development Kit (ADK) for tool-calling agent loops. Judge any framework by whether you can still see and control the underlying loop.

---

<a id="ch05"></a>
## 5. Evaluation and safety: knowing whether it works

*Why evaluation is the hard part, the basic eval recipe, scoring methods, RAG evals and regression tests for prompts.*

> **Video:** [chapter 5, 1:30](../videos/ch05/ch05-evaluation-and-safety.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p1/ch05)

### Why evaluation is the hard part

LLM output looks correct even when it is not, so "it seemed fine when I tried it" is not evidence. Real systems need **evals**: repeatable checks that tell you whether a change made things better or worse.

### The basic recipe

1. **Build a golden dataset**: a set of representative inputs with known-good outputs or clear pass criteria. Even a few dozen representative examples give you something repeatable to compare changes against.
2. **Run the system on every example** and record outputs.
3. **Score the outputs** (methods below).
4. **Compare across versions**: when you change a prompt, model, or retrieval setting, rerun the eval and diff the scores.

### Scoring methods

- **Exact checks**: for structured output, validate the schema and compare fields directly. Free and deterministic.
- **Classic metrics**: BLEU and ROUGE compare overlap with reference text. Useful for translation and summarization benchmarks, weak for open-ended quality.
- **LLM-as-judge**: a strong model scores another model's output against a rubric ("Is the answer faithful to the context? 1-5"). Useful for scaling review, but judges can make mistakes and show biases, including favoring certain styles. Check judge scores against human labels. Keep the judge model and rubric fixed during comparisons.
- **Human review**: the ground truth for subjective quality. Expensive, so sample it: review all failures and a slice of passes.

### Evaluating RAG systems

Score retrieval and generation separately, or you will not know which one broke:

- **Context precision / recall**: did retrieval return the right chunks, without junk?
- **Faithfulness**: is every claim in the answer supported by the retrieved context?
- **Response relevancy**: does the answer address the actual question?

The names above follow the RAGAS framework (faithfulness, response relevancy, context precision, context recall), which packages these metrics and is a good starting point.

### Regression testing for prompts

Treat prompts like code under version control. Before shipping a prompt change, rerun the golden dataset. A prompt change can fix one case while breaking another; rerun tests to check. Snapshot tests on structured output catch silent format drift.

### Safety basics

- **Prompt injection**: text inside user input or retrieved documents that tries to override your instructions ("Ignore previous rules and..."). Prompting and delimiters alone cannot reliably prevent injection. Delimiters help organize data, not enforce a security boundary. Limit tool permissions, validate tool arguments and outputs in code, and require approval for consequential actions.
- **Data leakage**: never send secrets, credentials, or personal data to a model unless the task needs it and the terms allow it. Redact what you can.
- **Jailbreaks**: attempts to bypass safety rules. Keep your own guardrails independent of the model's.
- **Over-trust**: put a human approval step in front of irreversible actions. Fluent output can still be wrong.

### Practical minimum for a student project

You do not need a full eval platform. Start with a spreadsheet of test inputs, expected behavior, and a pass/fail column. Rerun it whenever you change the prompt and add cases when you find new failures. A small set is a starting point, not a guarantee of coverage.

---

<a id="ch06"></a>
## 6. Fine-tuning: teaching the model new behavior

*How fine-tuning works, what it is good at, what it cannot do, and how to choose between prompting, RAG and fine-tuning.*

> **Video:** [chapter 6, 1:39](../videos/ch06/ch06-fine-tuning.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p1/ch06)

### What fine-tuning is

Prompting changes what the model sees. RAG changes what the model knows at answer time. **Fine-tuning** changes the model itself: you continue training a base model on your own examples so its default behavior shifts.

A fine-tuned model has seen your task many times during training, so it usually needs less instruction at inference time. The flip side: what it learned is baked into its weights. Changing that behavior means another training run, though you can still add fresh knowledge at runtime with RAG (chapter 3) without touching the weights.

### How it works

1. **Collect examples.** Each example is an input paired with its ideal output: a support question with the ideal reply, a sentence with its label, a document with its summary.
2. **Format them** the way the model expects, usually as chat messages (system, user, assistant) in JSONL files.
3. **Split** into three sets: train on the training set, use the validation set to compare runs and settings, and keep the test set untouched for a final check.
4. **Train.** Hosted fine-tuning APIs take the file and return a new model ID. For open-weight models you train yourself, the standard method is **LoRA** (Low-Rank Adaptation): the base weights stay frozen and the trainer learns small low-rank matrices that are added to selected layers. That trains a tiny fraction of the parameters, so it needs much less memory than full fine-tuning.
5. **Evaluate** on the held-out test set with the methods from chapter 5 before shipping anything.

### What fine-tuning is good at

- **More consistent format and style**: structured output and tone become noticeably more reliable than with prompting alone. It is still not a guarantee, so keep validating structured output in code (chapter 5).
- **Narrow classification tasks**: routing messages, labeling tickets, extracting fields, at high volume and low cost per call.
- **Domain vocabulary**: legal, medical, or internal jargon the base model fumbles.
- **Shorter prompts**: behavior that lives in the model does not need to be re-explained in every request.

### What it cannot do

- **Add facts reliably.** A fine-tuned model can still hallucinate, including about the data it was trained on. For knowledge, use RAG (chapter 3).
- **Stay current on its own.** Its baked-in knowledge freezes at training time; pair it with RAG or tools for anything that changes.
- **Replace prompt engineering.** Fine-tuning iterates slowly: every change means new data and a new training run. Get the task working with prompts first (chapter 2), and fine-tune when consistency or cost at scale demands it.

### Your dataset decides the result

The model picks up the patterns in your examples, including their mistakes.

- **Quality over quantity**: a small set of consistent, correct examples usually beats a large sloppy one. Start with a few dozen good examples, measure, and add data where evaluation shows failures.
- **Consistency**: same format, same tone, same rules in every example. Mixed conventions teach mixed behavior.
- **Coverage**: include the awkward cases, not just the easy ones. A pattern that rarely appears in training is learned weakly, if at all.
- **No leakage**: keep validation and test examples out of the training set, or your evaluation lies to you.

A practical workflow: prompt the base model, collect real outputs, correct the bad ones by hand, and use the corrected pairs as training data.

### Choosing between prompting, RAG, and fine-tuning

| Situation | Start with |
| --- | --- |
| Task is new or changing fast | Prompting |
| Needs private or current knowledge | RAG |
| Needs consistent format, style, or classification at scale | Fine-tuning |
| Knowledge plus strict behavior | RAG + fine-tuning |

This matches chapter 3's rule of thumb: fine-tune for behavior, RAG for knowledge.

### Costs and maintenance

- Training costs money or GPU time. Full fine-tuning of large models needs serious memory; LoRA reduces that enough that smaller open-weight models can often be fine-tuned on a single GPU, depending on model size and settings.
- Inference pricing for fine-tuned models varies by provider and model; check the current pricing page before committing.
- Treat behavior changes like code changes: keep the dataset, training configuration, and evaluation results together so you can reproduce or roll back.
- Providers deprecate base models. A fine-tuned model may need retraining when its base model is retired.
- One dated change worth knowing: OpenAI's self-serve fine-tuning API and dashboard shut down on 15 December 2026, ahead of the 6 January 2027 cutoff it had announced. Existing fine-tuned models keep serving until their base model retires, but new jobs need a LoRA run on open weights or another provider. Check the current deprecation page before planning a training run.

### Try it

Build a tiny dataset before touching any training code. Pick one narrow task, for example classifying messages as "question", "complaint", or "other", and write 30 input and ideal-output pairs by hand in chat format. Set 10 aside as your test set.

This is a learning exercise, not a production dataset; real training data needs more examples and careful review. The point is to feel where the difficulty actually is: if writing 30 consistent examples feels hard, the dataset is the bottleneck, not the training. Once the dataset exists, a hosted fine-tuning job or a LoRA script is the mechanical part, and chapter 5 covers how to check whether the result beats your prompt.

### Learn more

- [OpenAI fine-tuning guide](https://platform.openai.com/docs/guides/fine-tuning): how a hosted fine-tuning workflow looks end to end.
- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685): the original LoRA paper, readable after chapter 1.
- [Hugging Face PEFT: LoRA conceptual guide](https://huggingface.co/docs/peft/en/conceptual_guides/lora): practical details for fine-tuning open-weight models yourself.

---

<a id="ch07"></a>
## 7. Glossary and further resources

*The key terms in one place, plus where to keep learning.*

> **Video:** [chapter 7, 1:44](../videos/ch07/GenAI_Basics_Ch07_Glossary_and_Resources.mp4) · [on the course site](https://genai.ayushchougula.in/#/learn/p1/ch07)

### Glossary

- **Agent**: a system where an LLM decides which tools to call, in a loop, to reach a goal.
- **Agentic RAG**: retrieval called as a tool inside a loop: decompose the question, search per part, rerank, then answer with checkable quotes (chapter 20).
- **Approval token**: a single-use, expiring grant bound to one exact action and its arguments, consumed when the action runs (chapter 30).
- **Autocomplete**: inline suggestions of the next few lines of code as you type (chapter 16).
- **Cascade**: trying a cheap model first and moving up only when the answer is weak or the call fails (chapter 28).
- **Chain-of-thought**: prompting the model to reason step by step before the final answer.
- **Chunk**: a passage of a source document, the unit of storage and retrieval in RAG.
- **Coding agent**: an agent loop pointed at your repository: it reads files, edits them and runs tests to reach a goal (chapter 16).
- **Compaction**: summarising a long transcript so an agent can keep working when it nears the context limit; lossy by design (chapter 19).
- **Computer use**: an agent driving a screen or browser with clicks and keystrokes instead of an API (chapter 21).
- **Context rot**: the drop in a model's accuracy as the input grows, even below the context limit (chapter 19).
- **Context window**: the maximum number of tokens a model can consider at once.
- **Cost per successful task**: total spend, retries and corrections included, divided by the tasks that actually succeeded; the number routing should improve (chapter 28).
- **Diffusion model**: a model that generates images or video by removing noise step by step, guided by the prompt (chapter 15).
- **Embedding**: a vector that represents text so similar meanings have similar vectors.
- **Escalation**: sending a request to a stronger model because the cheap one was unsure, as opposed to a fallback after a failure (chapter 28).
- **Eval**: a repeatable test that scores model or system output.
- **Fallback**: retrying on another model or provider because the first call broke, not because the answer was weak (chapter 28).
- **Few-shot**: prompting with examples of the input-output behavior you want.
- **Fine-tuning**: additional training of a model on your examples to change its behavior.
- **Function calling / tool use**: the model returns a structured request for your code to run a function.
- **Handoff**: one agent passing a conversation or task to a specialist that then owns it (chapter 29).
- **GGUF**: the file format llama.cpp and Ollama load quantized models from (chapter 18).
- **Golden dataset**: curated test inputs with known-good outputs or pass criteria.
- **Hallucination**: fluent, confident output that is wrong.
- **Hybrid search**: combining vector similarity with keyword search.
- **Inference**: running a trained model to produce output.
- **Inpainting**: regenerating only a masked region of an image while the rest stays fixed (chapter 15).
- **Jailbreak**: input crafted to bypass a model's safety rules.
- **Knowledge cutoff**: the end date of a model's training data.
- **KV cache**: the memory holding attention keys and values for every token in context; it grows with context length and with concurrency (chapter 18).
- **Latent space**: the compressed grid of numbers a diffusion model works in, between the encoder and the decoder (chapter 15).
- **Latency**: the time from sending a request to getting a response; for streaming, often measured as time to first token.
- **LLM-as-judge**: using a model to score another model's output against a rubric.
- **MCP (Model Context Protocol)**: an open standard for connecting models to tool servers (chapters 8 and 17).
- **Multimodal**: a model that accepts more than text as input, such as images, PDFs or audio (chapter 13).
- **Negative prompt**: a list of things to leave out of a generated image, such as text or watermarks (chapter 15).
- **Open weights**: a model whose trained parameters you can download, though usually not its training data or full recipe (chapter 18).
- **Prompt injection**: instructions hidden in untrusted input that try to override your prompt.
- **Quantization**: storing a model's weights in fewer bits, which shrinks the file and speeds up decoding at a small cost in quality (chapter 18).
- **RAG (Retrieval-Augmented Generation)**: retrieving relevant data into the prompt so answers are grounded.
- **Retention**: how long a class of data is kept, and the job that enforces it (chapter 31).
- **Retrieval support**: the evidence behind one claim, ideally a quote that code can check against the cited passage (chapter 20).
- **Reasoning model**: a model trained to think through a problem in a hidden scratchpad before answering; thinking tokens are billed (chapter 13).
- **Redaction**: replacing identifiers with placeholders before data leaves your application, keeping the mapping locally (chapter 31).
- **Repair loop**: sending a validator's errors back to the model for a bounded number of retries, then refusing (chapter 27).
- **Reranking**: reordering retrieved candidates with a second model for better relevance.
- **RLHF**: training on human preference rankings to make answers more helpful.
- **Seed**: the starting noise for image generation; the same seed and prompt give the same image, so results are reproducible (chapter 15).
- **Structured output**: model output constrained to a JSON schema so code can parse it reliably; the schema stops malformed output, not wrong data (chapters 2 and 27).
- **Supervisor**: the agent in a multi-agent run that plans, delegates to workers and merges their results (chapter 29).
- **System prompt**: standing instructions that apply to every turn of a conversation.
- **Temperature**: sampling setting that controls output randomness.
- **Token**: the small chunk of text a model reads and writes; billing and limits are counted in tokens.
- **Tool poisoning**: instructions hidden in a tool description that steer the model, including descriptions that change after approval or target another server's tools (chapter 17).
- **Top-p (nucleus sampling)**: sampling limited to the smallest token set covering probability p.
- **Vector database**: a store that indexes embeddings for fast similarity search (FAISS, pgvector, Chroma, Pinecone).
- **Zero Data Retention (ZDR)**: a provider option that keeps request content out of abuse-monitoring logs, usually requiring approval and changing some endpoint behaviour (chapter 31).
- **Zero-shot**: asking for a task with no examples.

### Further resources

#### Interactive and official docs

- OpenAI API docs and cookbook: practical patterns for prompting, function calling, and evals (platform.openai.com/docs, cookbook.openai.com)
- Google AI for Developers: Gemini API quickstarts and guides (ai.google.dev)
- Anthropic docs: Claude prompting guides and tool use (docs.anthropic.com)
- Prompting Guide: community reference of prompting techniques with examples (promptingguide.ai)

#### Courses

- Hugging Face NLP course: free, hands-on transformers course (huggingface.co/learn/nlp-course)
- DeepLearning.AI short courses: focused one-to-two-hour courses on RAG, agents, and evals (deeplearning.ai/short-courses)

#### Foundational reading

- "Attention Is All You Need" (Vaswani et al., 2017): the transformer architecture modern LLMs are built on (arxiv.org/abs/1706.03762)
- "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models" (Wei et al., 2022): the reasoning-before-answer technique from chapter 2 (arxiv.org/abs/2201.11903)
- "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (Lewis et al., 2020): the original RAG paper behind chapter 3 (arxiv.org/abs/2005.11401)
- "ReAct: Synergizing Reasoning and Acting in Language Models" (Yao et al., 2022): the think-act-observe agent loop from chapter 4 (arxiv.org/abs/2210.03629)
- "Training Language Models to Follow Instructions with Human Feedback" (Ouyang et al., 2022): instruction tuning and RLHF from chapter 1 (arxiv.org/abs/2203.02155)
- "The Curious Case of Neural Text Degeneration" (Holtzman et al., 2019): nucleus sampling (top-p) from chapter 1 (arxiv.org/abs/1904.09751)
- "BLEU" (Papineni et al., 2002, aclanthology.org/P02-1040) and "ROUGE" (Lin, 2004, aclanthology.org/W04-1013): the classic text-overlap metrics mentioned in chapter 5
- 3Blue1Brown's neural network and transformer videos: the clearest visual explanation of what is inside the model

#### Tools worth knowing

- RAGAS: RAG evaluation metrics (docs.ragas.io)
- LangChain and LlamaIndex: orchestration and retrieval frameworks
- OpenAI Agents SDK and Google ADK: agent loops with tool use
- Model Context Protocol (MCP): open standard for connecting models to tools and data; see chapters 8 and 17 (modelcontextprotocol.io)

Pick one resource and build something small with it. Reading about RAG teaches less than one afternoon of making retrieval fail and fixing it.

---

**Next:** [Part 2 · Going further](02-going-further.md)
