# The guide in six documents

The course is six documents, one per part, instead of fifty-one separate files. Each document holds its chapters in order, numbered, so nothing about the reading order changed: chapter 20 is the fourth chapter of part 3, and its heading still says 20.

| Part | Chapters | What it covers |
| --- | --- | --- |
| [1. Foundations](01-foundations.md) | 1-7 | How LLMs work, prompting, RAG, agents, evaluation, fine-tuning and the glossary. |
| [2. Going further](02-going-further.md) | 8-18 | The model landscape, embeddings, production habits, voice, guarding actions, reasoning and multimodal input, the capstone, image and video, coding with AI, MCP, and running models locally. |
| [3. In production](03-in-production.md) | 19-31 | Context engineering, agentic RAG, computer use, tracing, caching, memory, testing agents, durable runs, structured outputs, routing, multi-agent systems, human approval and data privacy. |
| [4. Evaluation and safety](04-evaluation-and-safety.md) | 32-39 | Retrieval and online evaluation, documents into data, red-teaming, tool design, sandboxing, agent identity and synthetic test data. |
| [5. December 2026 frontier](05-frontier-2026.md) | 40-47 | Oversight at the moment of action, decision models, looped models, always-on agent fleets, the thinking bill, full-duplex voice, managed agent runtimes and containment. |
| [6. January 2027](06-january-2027.md) | 48-51 | Speculative decoding, what a training run costs, distillation, and instruction files. |

## Chapters

**Part 1: Foundations (chapters 1-7)**

1. [Foundations: how LLMs work](01-foundations.md#ch01)
2. [Prompt engineering](01-foundations.md#ch02)
3. [RAG: connecting models to your data](01-foundations.md#ch03)
4. [Agents and tools](01-foundations.md#ch04)
5. [Evaluation and safety](01-foundations.md#ch05)
6. [Fine-tuning](01-foundations.md#ch06)
7. [Glossary and resources](01-foundations.md#ch07)

**Part 2: Going further (chapters 8-18)**

8. [The model landscape](02-going-further.md#ch08)
9. [Embeddings and search](02-going-further.md#ch09)
10. [Production habits](02-going-further.md#ch10)
11. [Voice AI](02-going-further.md#ch11)
12. [Guarding agent actions](02-going-further.md#ch12)
13. [Reasoning models and multimodal inputs](02-going-further.md#ch13)
14. [Capstone: a small document Q&A app](02-going-further.md#ch14)
15. [Image and video generation](02-going-further.md#ch15)
16. [Coding with AI](02-going-further.md#ch16)
17. [MCP: one protocol for tools and context](02-going-further.md#ch17)
18. [Running models yourself](02-going-further.md#ch18)

**Part 3: In production (chapters 19-31)**

19. [Context engineering](03-in-production.md#ch19)
20. [Agentic RAG](03-in-production.md#ch20)
21. [Computer-use and browser agents](03-in-production.md#ch21)
22. [Tracing an agent run](03-in-production.md#ch22)
23. [Prompt caching and batching](03-in-production.md#ch23)
24. [Agent memory that survives the session](03-in-production.md#ch24)
25. [Testing agents](03-in-production.md#ch25)
26. [Agents that survive a crash](03-in-production.md#ch26)
27. [Structured outputs](03-in-production.md#ch27)
28. [Model routing and fallbacks](03-in-production.md#ch28)
29. [Multi-agent systems](03-in-production.md#ch29)
30. [Human in the loop](03-in-production.md#ch30)
31. [Data privacy in LLM apps](03-in-production.md#ch31)

**Part 4: Evaluation and safety (chapters 32-39)**

32. [Evaluating retrieval](04-evaluation-and-safety.md#ch32)
33. [Documents into data](04-evaluation-and-safety.md#ch33)
34. [Online evaluation](04-evaluation-and-safety.md#ch34)
35. [Red-teaming your own app](04-evaluation-and-safety.md#ch35)
36. [Designing tools an agent can use](04-evaluation-and-safety.md#ch36)
37. [Running code an agent wrote](04-evaluation-and-safety.md#ch37)
38. [Who the agent acts as](04-evaluation-and-safety.md#ch38)
39. [Synthetic test data](04-evaluation-and-safety.md#ch39)

**Part 5: December 2026 frontier (chapters 40-47)**

40. [Oversight at the moment of action](05-frontier-2026.md#ch40)
41. [Decision models](05-frontier-2026.md#ch41)
42. [Looped models](05-frontier-2026.md#ch42)
43. [Agents that keep working](05-frontier-2026.md#ch43)
44. [The thinking bill](05-frontier-2026.md#ch44)
45. [Full-duplex voice](05-frontier-2026.md#ch45)
46. [The managed agent runtime](05-frontier-2026.md#ch46)
47. [Containment](05-frontier-2026.md#ch47)

**Part 6: January 2027 (chapters 48-51)**

48. [Speculative decoding](06-january-2027.md#ch48)
49. [What a training run costs](06-january-2027.md#ch49)
50. [Distillation](06-january-2027.md#ch50)
51. [Instruction files](06-january-2027.md#ch51)

## Chapter anchors

Every chapter keeps a stable anchor, `ch01` to `ch51`, on its heading. A link to a chapter is the document plus the anchor:

- chapter 20: [`docs/03-in-production.md#ch20`](03-in-production.md#ch20)
- chapter 7: [`docs/01-foundations.md#ch07`](01-foundations.md#ch07)

The old per-chapter files (`docs/01-foundations/03-rag.md` and so on) no longer exist, so a link to one of those paths does not resolve. Use the anchor form above instead.

Chapters 1 to 16 also have a video, linked at the top of the chapter and played on [the course site](https://genai.ayushchougula.in). Every chapter has a runnable example in [`../examples`](../examples/README.md), in the folder for the same part.
