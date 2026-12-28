# Videos

One narrated explainer video per chapter, for chapters 1 to 16, in the visual style set out in [STYLE.md](STYLE.md). The [course site](https://genai.ayushchougula.in) plays them, and every chapter of the five documents links to its video at the top.

| Chapter | Title | File | Length | Written chapter |
| --- | --- | --- | --- | --- |
| 1 | [Foundations: how LLMs work](https://genai.ayushchougula.in/#/learn/p1/ch01) | [`videos/ch01/ch01-foundations.mp4`](ch01/ch01-foundations.mp4) | 2:04 | [`docs/01-foundations.md#ch01`](../docs/01-foundations.md#ch01) |
| 2 | [Prompt engineering](https://genai.ayushchougula.in/#/learn/p1/ch02) | [`videos/ch02/ch02-prompting.mp4`](ch02/ch02-prompting.mp4) | 1:24 | [`docs/01-foundations.md#ch02`](../docs/01-foundations.md#ch02) |
| 3 | [RAG: connecting models to your data](https://genai.ayushchougula.in/#/learn/p1/ch03) | [`videos/ch03/ch03-rag.mp4`](ch03/ch03-rag.mp4) | 2:11 | [`docs/01-foundations.md#ch03`](../docs/01-foundations.md#ch03) |
| 4 | [Agents and tools](https://genai.ayushchougula.in/#/learn/p1/ch04) | [`videos/ch04/ch04-agents.mp4`](ch04/ch04-agents.mp4) | 2:00 | [`docs/01-foundations.md#ch04`](../docs/01-foundations.md#ch04) |
| 5 | [Evaluation and safety](https://genai.ayushchougula.in/#/learn/p1/ch05) | [`videos/ch05/ch05-evaluation-and-safety.mp4`](ch05/ch05-evaluation-and-safety.mp4) | 1:30 | [`docs/01-foundations.md#ch05`](../docs/01-foundations.md#ch05) |
| 6 | [Fine-tuning](https://genai.ayushchougula.in/#/learn/p1/ch06) | [`videos/ch06/ch06-fine-tuning.mp4`](ch06/ch06-fine-tuning.mp4) | 1:39 | [`docs/01-foundations.md#ch06`](../docs/01-foundations.md#ch06) |
| 7 | [Glossary and resources](https://genai.ayushchougula.in/#/learn/p1/ch07) | [`videos/ch07/GenAI_Basics_Ch07_Glossary_and_Resources.mp4`](ch07/GenAI_Basics_Ch07_Glossary_and_Resources.mp4) | 1:44 | [`docs/01-foundations.md#ch07`](../docs/01-foundations.md#ch07) |
| 8 | [The model landscape](https://genai.ayushchougula.in/#/learn/p2/ch08) | [`videos/ch08/GenAI_Basics_Ch08_Model_Landscape.mp4`](ch08/GenAI_Basics_Ch08_Model_Landscape.mp4) | 2:20 | [`docs/02-going-further.md#ch08`](../docs/02-going-further.md#ch08) |
| 9 | [Embeddings and search](https://genai.ayushchougula.in/#/learn/p2/ch09) | [`videos/ch09/GenAI_Basics_Ch09.mp4`](ch09/GenAI_Basics_Ch09.mp4) | 1:21 | [`docs/02-going-further.md#ch09`](../docs/02-going-further.md#ch09) |
| 10 | [Production habits](https://genai.ayushchougula.in/#/learn/p2/ch10) | [`videos/ch10/GenAI_Basics_Ch10.mp4`](ch10/GenAI_Basics_Ch10.mp4) | 1:14 | [`docs/02-going-further.md#ch10`](../docs/02-going-further.md#ch10) |
| 11 | [Voice AI](https://genai.ayushchougula.in/#/learn/p2/ch11) | [`videos/ch11/ch11-voice-ai.mp4`](ch11/ch11-voice-ai.mp4) | 1:27 | [`docs/02-going-further.md#ch11`](../docs/02-going-further.md#ch11) |
| 12 | [Guarding agent actions](https://genai.ayushchougula.in/#/learn/p2/ch12) | [`videos/ch12/ch12-guarding-agent-actions.mp4`](ch12/ch12-guarding-agent-actions.mp4) | 1:21 | [`docs/02-going-further.md#ch12`](../docs/02-going-further.md#ch12) |
| 13 | [Reasoning models and multimodal inputs](https://genai.ayushchougula.in/#/learn/p2/ch13) | [`videos/ch13/ch13-reasoning-and-multimodal.mp4`](ch13/ch13-reasoning-and-multimodal.mp4) | 1:11 | [`docs/02-going-further.md#ch13`](../docs/02-going-further.md#ch13) |
| 14 | [Capstone: a small document Q&A app](https://genai.ayushchougula.in/#/learn/p2/ch14) | [`videos/ch14/ch14-capstone.mp4`](ch14/ch14-capstone.mp4) | 1:12 | [`docs/02-going-further.md#ch14`](../docs/02-going-further.md#ch14) |
| 15 | [Image and video generation](https://genai.ayushchougula.in/#/learn/p2/ch15) | [`videos/ch15/ch15-image-and-video-generation.mp4`](ch15/ch15-image-and-video-generation.mp4) | 1:30 | [`docs/02-going-further.md#ch15`](../docs/02-going-further.md#ch15) |
| 16 | [Coding with AI](https://genai.ayushchougula.in/#/learn/p2/ch16) | [`videos/ch16/ch16-coding-with-ai.mp4`](ch16/ch16-coding-with-ai.mp4) | 1:33 | [`docs/02-going-further.md#ch16`](../docs/02-going-further.md#ch16) |

Each `chNN/` folder holds the finished `.mp4` and the files that produced it: the narration or script, the timing, the scene markup, and the render and mux scripts. Chapters 1 to 4 keep only the caption and scene-plan files; chapters 5 to 16 keep the full build chain. Shared helpers live in [`tools/`](tools/), and [`ch11-12-src/`](ch11-12-src/) holds the scene source chapters 11 and 12 share.

Chapters 17 to 43 are written only, with no video. In the documents they sit in the same part as the chapters that have one: part 2 covers chapters 8 to 18, and parts 3 to 5 are text only.
