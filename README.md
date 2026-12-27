# GenAI Basics

A practical introduction to Generative AI for students and developers who want to understand how modern AI systems work and start building with them.

This guide focuses on concepts you will actually use: how large language models generate text, how to prompt them well, how to ground them with your own data (RAG), how to give them tools (agents), and how to check that they work (evaluation).

## Who this is for

- Students taking a GenAI or ML course who want a clear reference alongside lectures
- Developers who can code and want to add AI features to a project
- Anyone preparing for interviews or internships that involve LLMs

You only need basic programming knowledge (any language). The code examples use Python.

## Contents

1. [Foundations: what Generative AI is and how LLMs work](docs/01-foundations.md)
2. [Prompt engineering: getting useful output reliably](docs/02-prompt-engineering.md)
3. [RAG: connecting models to your own data](docs/03-rag.md)
4. [Agents and tools: from chatbot to system](docs/04-agents-and-tools.md)
5. [Evaluation and safety: knowing whether it works](docs/05-evaluation-and-safety.md)
6. [Fine-tuning: teaching the model new behavior](docs/06-fine-tuning.md)
7. [Glossary and further resources](docs/07-glossary-and-resources.md)
8. [The model landscape: picking models and keeping up](docs/08-model-landscape.md)
9. [Embeddings and search: how machines compare meaning](docs/09-embeddings-and-search.md)
10. [Production habits: cost, latency and failure](docs/10-production-habits.md)
11. [Voice AI: speech in, speech out](docs/11-voice-ai.md)
12. [Guarding agent actions: policy checks before tools run](docs/12-guarding-agent-actions.md)
13. [Reasoning models and multimodal inputs](docs/13-reasoning-and-multimodal.md)
14. [Capstone: design, build and ship a small GenAI app](docs/14-capstone.md)
15. [Image and video generation: diffusion, prompting and editing](docs/15-image-and-video-generation.md)
16. [Coding with AI: assistants, agents and review habits](docs/16-coding-with-ai.md)
17. [MCP: one protocol for tools and context](docs/17-model-context-protocol.md)
18. [Running models yourself: open weights, quantization and fit](docs/18-running-models-locally.md)
19. [Context engineering: what actually goes in the window](docs/19-context-engineering.md)
20. [Agentic RAG: search as a tool, with citations you can check](docs/20-agentic-rag.md)
21. [Computer-use and browser agents](docs/21-computer-use-agents.md)
22. [Tracing an agent run: spans, and how to read them](docs/22-tracing-agent-runs.md)
23. [Prompt caching and batching: paying less for the same tokens](docs/23-prompt-caching-and-batching.md)
24. [Agent memory that survives the session](docs/24-agent-memory.md)
25. [Testing agents: trajectories, graders, pass^k](docs/25-testing-agents.md)
26. [Agents that survive a crash](docs/26-durable-agents.md)
27. [Structured outputs: schemas, strict mode and the repair loop](docs/27-structured-outputs.md)
28. [Model routing and fallbacks: the cheap path and the safe path](docs/28-model-routing-and-fallbacks.md)
29. [Multi-agent systems: supervisors, handoffs and when not to](docs/29-multi-agent-systems.md)
30. [Human in the loop: approvals, interrupts and review queues](docs/30-human-in-the-loop.md)
31. [Data privacy in LLM apps: what leaves, what stays, what you delete](docs/31-data-privacy.md)
32. [Evaluating retrieval: recall, ranking and grounded answers](docs/32-rag-evaluation.md)
33. [Documents into data: reading order, checks and the review queue](docs/33-documents-into-data.md)
34. [Online evaluation: sampled judges, honest rates and drift](docs/34-online-evaluation.md)
35. [Red-teaming your own app: a case file and two numbers](docs/35-red-teaming.md)
36. [Designing tools an agent can use: names, descriptions and errors](docs/36-designing-tools.md)
37. [Running code an agent wrote, without trusting it](docs/37-sandboxing-agent-code.md)
38. [Who the agent acts as: identity, scopes and credentials](docs/38-agent-identity-and-credentials.md)
39. [Synthetic test data: cases you did not think of](docs/39-synthetic-test-data.md)
40. [Oversight at the moment of action: allow, ask, deny](docs/40-oversight-at-the-action.md)
41. [Decision models: a probability instead of a paragraph](docs/41-decision-models.md)
42. [Looped models: depth without more parameters](docs/42-looped-models.md)
43. [Agents that keep working: remote fleets, quotas and the bill](docs/43-always-on-agents.md)

Runnable examples live in [examples/](examples/).

## Suggested path

Read the chapters in order the first time. Each one builds on the previous: prompting makes more sense once you know how generation works, RAG is a prompting technique at its core, agents combine tools with prompting, evaluation wraps around all of it, and fine-tuning builds on everything before it. Chapter 14 pulls everything together into one small project. Chapters 15 to 43 stand alone; read them any time after chapter 1, though chapter 17 assumes chapter 4's function calling, chapter 18 builds on chapter 1's tokens, chapter 19 assumes chapters 4 and 10, chapter 20 builds on chapters 3 and 9, chapter 21 needs chapters 4 and 12, chapter 22 needs chapters 4 and 10, chapter 23 needs chapters 10 and 19, chapter 24 builds on chapters 12 and 19, chapter 25 builds on chapter 5, and chapter 26 builds on chapters 10 and 22, chapter 27 builds on chapters 2 and 13, chapter 28 builds on chapters 8 and 23, chapter 29 builds on chapters 4 and 22, chapter 30 builds on chapters 12 and 26, chapter 31 builds on chapters 19 and 24, chapter 32 builds on chapters 3 and 25, chapter 33 builds on chapters 13 and 27, chapter 34 builds on chapters 22 and 25, chapter 35 builds on chapters 12 and 17, chapter 36 builds on chapter 4, chapter 37 builds on chapters 12 and 26, chapter 38 builds on chapters 12 and 31, and chapter 39 builds on chapters 25 and 32, chapter 40 builds on chapters 12 and 30, chapter 41 builds on chapters 28 and 34, chapter 42 builds on chapters 1 and 18, and chapter 43 builds on chapters 26 and 37. Chapter 8 is a dated snapshot of the current model landscape; read it any time after chapter 1 and check its sources for updates.

After reading, run the examples in [examples/](examples/) and modify them. Changing a working example teaches faster than reading another chapter.

