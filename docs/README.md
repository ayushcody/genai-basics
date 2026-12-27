# Chapters

The 43 written chapters, in reading order. Each file keeps its chapter number, so the number in the name is the order and existing links stay stable as chapters are added.

| Part | Chapters | What it covers |
| --- | --- | --- |
| [1. Foundations](01-foundations/) | 1-7 | How LLMs work, prompting, RAG, agents, evaluation, fine-tuning, and the glossary |
| [2. Going further](02-going-further/) | 8-18 | The model landscape, embeddings, production habits, voice, guarding actions, reasoning and multimodal input, the capstone, image and video, coding with AI, MCP, and running models locally |
| [3. In production](03-in-production/) | 19-31 | Context engineering, agentic RAG, computer use, tracing, caching, memory, testing agents, durable runs, structured outputs, routing, multi-agent systems, human approval, and data privacy |
| [4. Evaluation and safety](04-evaluation-and-safety/) | 32-39 | Retrieval and online evaluation, documents into data, red-teaming, tool design, sandboxing, agent identity, and synthetic test data |
| [5. December 2026 frontier](05-frontier-2026/) | 40-43 | Oversight at the moment of action, decision models, looped models, and always-on agent fleets |

## Part 1: Foundations (chapters 1-7)

1. [Foundations: what Generative AI is and how LLMs work](01-foundations/01-foundations.md)
2. [Prompt engineering: getting useful output reliably](01-foundations/02-prompt-engineering.md)
3. [RAG: connecting models to your own data](01-foundations/03-rag.md)
4. [Agents and tools: from chatbot to system](01-foundations/04-agents-and-tools.md)
5. [Evaluation and safety: knowing whether it works](01-foundations/05-evaluation-and-safety.md)
6. [Fine-tuning: teaching the model new behavior](01-foundations/06-fine-tuning.md)
7. [Glossary and further resources](01-foundations/07-glossary-and-resources.md)

## Part 2: Going further (chapters 8-18)

8. [The model landscape: picking models and keeping up](02-going-further/08-model-landscape.md)
9. [Embeddings and search: how machines compare meaning](02-going-further/09-embeddings-and-search.md)
10. [Production habits: cost, latency and failure](02-going-further/10-production-habits.md)
11. [Voice AI: speech in, speech out](02-going-further/11-voice-ai.md)
12. [Guarding agent actions: policy checks before tools run](02-going-further/12-guarding-agent-actions.md)
13. [Reasoning models and multimodal inputs](02-going-further/13-reasoning-and-multimodal.md)
14. [Capstone: design, build and ship a small GenAI app](02-going-further/14-capstone.md)
15. [Image and video generation: diffusion, prompting and editing](02-going-further/15-image-and-video-generation.md)
16. [Coding with AI: assistants, agents and review habits](02-going-further/16-coding-with-ai.md)
17. [MCP: one protocol for tools and context](02-going-further/17-model-context-protocol.md)
18. [Running models yourself: open weights, quantization and fit](02-going-further/18-running-models-locally.md)

## Part 3: In production (chapters 19-31)

19. [Context engineering: what actually goes in the window](03-in-production/19-context-engineering.md)
20. [Agentic RAG: search as a tool, with citations you can check](03-in-production/20-agentic-rag.md)
21. [Computer-use and browser agents](03-in-production/21-computer-use-agents.md)
22. [Tracing an agent run: spans, and how to read them](03-in-production/22-tracing-agent-runs.md)
23. [Prompt caching and batching: paying less for the same tokens](03-in-production/23-prompt-caching-and-batching.md)
24. [Agent memory that survives the session](03-in-production/24-agent-memory.md)
25. [Testing agents: trajectories, graders, pass^k](03-in-production/25-testing-agents.md)
26. [Agents that survive a crash](03-in-production/26-durable-agents.md)
27. [Structured outputs: schemas, strict mode and the repair loop](03-in-production/27-structured-outputs.md)
28. [Model routing and fallbacks: the cheap path and the safe path](03-in-production/28-model-routing-and-fallbacks.md)
29. [Multi-agent systems: supervisors, handoffs and when not to](03-in-production/29-multi-agent-systems.md)
30. [Human in the loop: approvals, interrupts and review queues](03-in-production/30-human-in-the-loop.md)
31. [Data privacy in LLM apps: what leaves, what stays, what you delete](03-in-production/31-data-privacy.md)

## Part 4: Evaluation and safety (chapters 32-39)

32. [Evaluating retrieval: recall, ranking and grounded answers](04-evaluation-and-safety/32-rag-evaluation.md)
33. [Documents into data: reading order, checks and the review queue](04-evaluation-and-safety/33-documents-into-data.md)
34. [Online evaluation: sampled judges, honest rates and drift](04-evaluation-and-safety/34-online-evaluation.md)
35. [Red-teaming your own app: a case file and two numbers](04-evaluation-and-safety/35-red-teaming.md)
36. [Designing tools an agent can use: names, descriptions and errors](04-evaluation-and-safety/36-designing-tools.md)
37. [Running code an agent wrote, without trusting it](04-evaluation-and-safety/37-sandboxing-agent-code.md)
38. [Who the agent acts as: identity, scopes and credentials](04-evaluation-and-safety/38-agent-identity-and-credentials.md)
39. [Synthetic test data: cases you did not think of](04-evaluation-and-safety/39-synthetic-test-data.md)

## Part 5: December 2026 frontier (chapters 40-43)

40. [Oversight at the moment of action: allow, ask, deny](05-frontier-2026/40-oversight-at-the-action.md)
41. [Decision models: a probability instead of a paragraph](05-frontier-2026/41-decision-models.md)
42. [Looped models: depth without more parameters](05-frontier-2026/42-looped-models.md)
43. [Agents that keep working: remote fleets, quotas and the bill](05-frontier-2026/43-always-on-agents.md)

Chapters 1 to 16 also have a video lesson on [the course site](https://genai.ayushchougula.in). Every chapter has a runnable example in [`../examples`](../examples/README.md), in the folder for the same part.
