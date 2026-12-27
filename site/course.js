window.COURSE = {
  title: "GenAI Basics",
  subtitle: "A hands-on, plain-English course on how generative AI works and how to build with it.",
  author: "Ayush Chougula",
  repo: "https://github.com/ayushcody/genai-basics",
  outcomes: [
    "Explain how LLMs work: tokens, context windows, temperature and embeddings",
    "Write prompts that give reliable output, and iterate on them",
    "Build RAG and agent systems, and know when to fine-tune instead",
    "Evaluate and guard GenAI apps before they reach users",
    "Pick models, control cost and latency, and handle failures",
    "Understand how voice agents are put together",
    "Keep a long agent run working: context budgets, checkable citations, memory, testing and crash recovery",
    "Ship it responsibly: schema-checked output, routing and fallbacks, bounded multi-agent work, approvals, and a data policy you can explain",
    "Measure what you ship: retrieval metrics and grounded answers, documents turned into checked data, live evaluation with honest rates, and a red-team suite that grows",
    "Build the parts around the model: tools a model can actually use, generated code that runs without being trusted, agent credentials scoped to one user and one action, and an eval set that grows past what you can hand-write",
    "Work with what shipped in December 2026: oversight that verdicts each action before it runs, decision models that return a probability instead of a paragraph, looped models that buy depth with compute, and fleets that keep working after you close the laptop"
  ],
  sections: [
    { title: "Foundations", lessons: [
      { id:"ch01", src:"/videos/ch01/ch01-foundations.mp4", n:1, title:"Foundations: how LLMs work", dur:124, doc:"01-foundations/01-foundations.md", about:"Generative vs. predictive models, how an LLM generates text, tokens and context windows, temperature, and embeddings as numbers." },
      { id:"ch02", src:"/videos/ch02/ch02-prompting.mp4", n:2, title:"Prompt engineering", dur:84, doc:"01-foundations/02-prompt-engineering.md", about:"The anatomy of a good prompt, core techniques, a before-and-after example, and an iteration loop that works." },
      { id:"ch03", src:"/videos/ch03/ch03-rag.mp4", n:3, title:"RAG: connecting models to your data", dur:131, doc:"01-foundations/03-rag.md", about:"The retrieval pipeline, why chunking matters, retrieval quality knobs, failure modes, and RAG vs. fine-tuning." }
    ]},
    { title: "Building systems", lessons: [
      { id:"ch04", src:"/videos/ch04/ch04-agents.mp4", n:4, title:"Agents and tools", dur:120, doc:"01-foundations/04-agents-and-tools.md", about:"From chatbot to system: the agent loop, function calling, why agents fail, guardrails and multi-agent setups." },
      { id:"ch05", src:"/videos/ch05/ch05-evaluation-and-safety.mp4", n:5, title:"Evaluation and safety", dur:90, doc:"01-foundations/05-evaluation-and-safety.md", about:"Why evaluation is the hard part, the basic eval recipe, scoring methods, RAG evals and regression tests for prompts." },
      { id:"ch06", src:"/videos/ch06/ch06-fine-tuning.mp4", n:6, title:"Fine-tuning", dur:99, doc:"01-foundations/06-fine-tuning.md", about:"How fine-tuning works, what it is good at, what it cannot do, and how to choose between prompting, RAG and fine-tuning." },
      { id:"ch07", src:"/videos/ch07/GenAI_Basics_Ch07_Glossary_and_Resources.mp4", n:7, title:"Glossary and resources", dur:104, doc:"01-foundations/07-glossary-and-resources.md", about:"The key terms in one place, plus where to keep learning." }
    ]},
    { title: "Going further", lessons: [
      { id:"ch08", src:"/videos/ch08/GenAI_Basics_Ch08_Model_Landscape.mp4", n:8, title:"The model landscape", dur:140, doc:"02-going-further/08-model-landscape.md", about:"Pick a model tier per workflow, plan for retirements, MCP as one plug for tools, and how to keep up. A December 2026 snapshot." },
      { id:"ch09", src:"/videos/ch09/GenAI_Basics_Ch09.mp4", n:9, title:"Embeddings and search", dur:81, doc:"02-going-further/09-embeddings-and-search.md", about:"What an embedding is, cosine similarity, semantic search in four steps, and why keyword search is not enough." },
      { id:"ch10", src:"/videos/ch10/GenAI_Basics_Ch10.mp4", n:10, title:"Production habits", dur:74, doc:"02-going-further/10-production-habits.md", about:"Tokens as your unit of cost and speed, streaming, retries, caching, logging and keeping keys safe." },
      { id:"ch11", src:"/videos/ch11/ch11-voice-ai.mp4", n:11, title:"Voice AI", dur:87, doc:"02-going-further/11-voice-ai.md", about:"The speech-to-text, LLM, text-to-speech pipeline, why latency decides everything, barge-in, and telephony basics." },
      { id:"ch12", src:"/videos/ch12/ch12-guarding-agent-actions.mp4", n:12, title:"Guarding agent actions", dur:81, doc:"02-going-further/12-guarding-agent-actions.md", about:"Policy checks before tools run, least privilege, human approval, and treating retrieved content as data." },
      { id:"ch13", src:"/videos/ch13/ch13-reasoning-and-multimodal.mp4", n:13, title:"Reasoning models and multimodal inputs", dur:71, doc:"02-going-further/13-reasoning-and-multimodal.md", about:"Models that think before they answer, the effort dial and what it costs, prompting them with goals not steps, images and audio as tokens, and the extract, validate, retry loop." },
      { id:"ch14", src:"/videos/ch14/ch14-capstone.mp4", n:14, title:"Capstone: a small document Q&A app", dur:72, doc:"02-going-further/14-capstone.md", about:"Plan, build and ship a document Q&A assistant: golden questions first, the simplest pipeline, one change at a time, safe and production-shaped, then keep checking." },
      { id:"ch15", src:"/videos/ch15/ch15-image-and-video-generation.mp4", n:15, title:"Image and video generation", dur:90, doc:"02-going-further/15-image-and-video-generation.md", about:"How image models turn noise into pictures, the latent space shortcut, prompting like a shot list, editing instead of regenerating, and the cost and rules of video." },
      { id:"ch16", src:"/videos/ch16/ch16-coding-with-ai.mp4", n:16, title:"Coding with AI", dur:93, doc:"02-going-further/16-coding-with-ai.md", about:"Autocomplete, chat and coding agents, giving the assistant the right context, reviewing plausible-but-wrong code, and tests as the safety net." }
    ]},
    { title: "Building it yourself", lessons: [
      { id:"ch17", n:17, title:"MCP: one protocol for tools and context", doc:"02-going-further/17-model-context-protocol.md", about:"Hosts, clients and servers, what a server exposes, the JSON-RPC messages behind tools/list and tools/call, the two kinds of error, and the security rules that stop a tool server becoming a hole." },
      { id:"ch18", n:18, title:"Running models yourself", doc:"02-going-further/18-running-models-locally.md", about:"Open weights, quantization, the engines, and the arithmetic that tells you whether a model fits in memory before you download it." }
    ]},
    { title: "Current practice", lessons: [
      { id:"ch19", n:19, title:"Context engineering", doc:"03-in-production/19-context-engineering.md", about:"Why answers get worse as the window fills, where the tokens actually go, and the three levers: compaction, clearing old tool results, and memory outside the window." },
      { id:"ch20", n:20, title:"Agentic RAG", doc:"03-in-production/20-agentic-rag.md", about:"Why one retrieval pass fails a two-part question, the decompose, search, rerank and answer loop, and citations that code can check." },
      { id:"ch21", n:21, title:"Computer-use and browser agents", doc:"03-in-production/21-computer-use-agents.md", about:"Agents that click and type, how well they actually do on long real tasks, and the harness that makes them safe: re-observe, verify state, ask the user, stop." },
      { id:"ch22", n:22, title:"Tracing an agent run", doc:"03-in-production/22-tracing-agent-runs.md", about:"One run as a tree of spans in the OpenTelemetry GenAI shape: a span per model call and per tool call, retries as siblings, tokens counted once, and five questions that find where a run broke." },
      { id:"ch23", n:23, title:"Prompt caching and batching", doc:"03-in-production/23-prompt-caching-and-batching.md", about:"Why prompt layout decides the cache hit rate, the write premium against the read discount, the break-even hit rate, and when to move work to a batch API." },
      { id:"ch24", n:24, title:"Agent memory that survives the session", doc:"03-in-production/24-agent-memory.md", about:"What to store and what never to, extraction with a key, merge and supersede so a contradiction keeps its history, TTL expiry, recall inside a token budget, and why a memory that reads like an instruction is data." },
      { id:"ch25", n:25, title:"Testing agents", doc:"03-in-production/25-testing-agents.md", about:"Outcome, trajectory and consistency: tool precision and recall against a gold run, plan scored apart from execution, pass^k for reliability, and a judge calibrated against human labels instead of trusted." },
      { id:"ch26", n:26, title:"Agents that survive a crash", doc:"03-in-production/26-durable-agents.md", about:"The journal as the state, write-ahead steps, resume and replay, idempotency keys for tools that move money, long waits as durable timers, a spend ceiling, and a corrupted journal that fails loudly." },
      { id:"ch27", n:27, title:"Structured outputs", doc:"03-in-production/27-structured-outputs.md", about:"What a schema on the request can promise, how to write one your checker can use, the three layers of checking, and a repair loop that feeds the validator's errors back before refusing." },
      { id:"ch28", n:28, title:"Model routing and fallbacks", doc:"03-in-production/28-model-routing-and-fallbacks.md", about:"Capability first, price second: the cascade, what a confidence score is worth, escalation against fallback, and cost per successful task measured instead of assumed." },
      { id:"ch29", n:29, title:"Multi-agent systems", doc:"03-in-production/29-multi-agent-systems.md", about:"Supervisors, handoffs and pipelines, the 15x token bill, why the lead merges claims with sources instead of summaries, bounding fan-out, and when one loop is better." },
      { id:"ch30", n:30, title:"Human in the loop", doc:"03-in-production/30-human-in-the-loop.md", about:"What an approver has to see, the four properties of an approval that holds, risk tiers, batching to protect attention, and measuring whether the gate works." },
      { id:"ch31", n:31, title:"Data privacy in LLM apps", doc:"03-in-production/31-data-privacy.md", about:"What leaves your app, what your provider keeps and on which tier, redaction with placeholders, logs that hold shape not content, and a deletion path that reaches everywhere." }
    ]},
    { title: "Evaluation and hardening", lessons: [
      { id:"ch32", n:32, title:"Evaluating retrieval", doc:"04-evaluation-and-safety/32-rag-evaluation.md", about:"A golden set written from the corpus, recall@k, precision@k, MRR and nDCG, citation checks that need no model, and a gate that fails on retrieval first." },
      { id:"ch33", n:33, title:"Documents into data", doc:"04-evaluation-and-safety/33-documents-into-data.md", about:"Reading order for two-column pages, anchored extraction, amounts in minor units, the checks a document implies about itself, and a review queue with page provenance." },
      { id:"ch34", n:34, title:"Online evaluation", doc:"04-evaluation-and-safety/34-online-evaluation.md", about:"Sampled judges calibrated against human labels, Wilson bounds so a quiet week does not page anyone, canaries and shadow traffic, and drift you can read." },
      { id:"ch35", n:35, title:"Red-teaming your own app", doc:"04-evaluation-and-safety/35-red-teaming.md", about:"The attacks that work, from encoded payloads to tool poisoning, the two numbers that keep a filter honest, and the guards that are code rather than prompt." }
    ]},
    { title: "Building it safely", lessons: [
      { id:"ch36", n:36, title:"Designing tools an agent can use", doc:"04-evaluation-and-safety/36-designing-tools.md", about:"What the model actually reads: the name, the description, the parameter schema and the error text. The five failures that cost tool calls, a description pattern that works, error text as an instruction, and tool selection measured instead of felt." },
      { id:"ch37", n:37, title:"Running code an agent wrote", doc:"04-evaluation-and-safety/37-sandboxing-agent-code.md", about:"Generated code is untrusted input. A policy check before the run, caps during it (wall clock, output, files, environment), the artefact verified instead of the claim, and the honest limits of a subprocess sandbox." },
      { id:"ch38", n:38, title:"Who the agent acts as", doc:"04-evaluation-and-safety/38-agent-identity-and-credentials.md", about:"Whose authority a tool call carries: shared service tokens and what they leak, the broker that issues scoped short-lived audience-bound tokens, refusing escalation instead of clamping it, and the confused deputy." },
      { id:"ch39", n:39, title:"Synthetic test data", doc:"04-evaluation-and-safety/39-synthetic-test-data.md", about:"Growing an eval set past the questions you thought of: templates and logs as sources, a filter funnel for answerability, leaked answers, near-duplicates and intent balance, a review sample on a fixed stride, and three traps." }
    ]},
    { title: "December 2026 frontier", lessons: [
      { id:"ch40", n:40, title:"Oversight at the moment of action", doc:"05-frontier-2026/40-oversight-at-the-action.md", about:"Allow, ask or deny, decided before the action runs: rules first and a model only on the residue, why a single AI monitor can be fooled by the page it is judging, the alert funnel that eats escalations, and the five numbers that tell you whether oversight works." },
      { id:"ch41", n:41, title:"Decision models", doc:"05-frontier-2026/41-decision-models.md", about:"A model that returns a calibrated probability and zero output tokens: yes/no, single select and rubric questions, a threshold set from what each mistake costs, an abstain band for the scores that mean nothing, and the reliability table that proves the number." },
      { id:"ch42", n:42, title:"Looped models", doc:"05-frontier-2026/42-looped-models.md", about:"GLM-5.4 stores 78 layers and executes 106: how a block runs twice, why the second pass reuses the first pass's attention selection and keeps only a 128 token window, and what that does to parameters, compute and KV." },
      { id:"ch43", n:43, title:"Agents that keep working", doc:"05-frontier-2026/43-always-on-agents.md", about:"Remote agents that run while your laptop sleeps: fleets, quotas and the bill, the runaway loop, the double claim, the review bottleneck, and the four controls that keep a fleet honest." }
    ]}
  ]
};

