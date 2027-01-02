# GenAI Basics

A practical introduction to Generative AI for students and developers who want to understand how modern AI systems work and start building with them.

This guide focuses on concepts you will actually use: how large language models generate text, how to prompt them well, how to ground them with your own data (RAG), how to give them tools (agents), and how to check that they work (evaluation).

Course site: **[genai.ayushchougula.in](https://genai.ayushchougula.in)**. 51 chapters, runnable Python for each idea, and a video lesson for the first sixteen chapters.

## Start here

- **Read**: [Part 1 · Foundations](docs/01-foundations.md), then [Part 2 · Going further](docs/02-going-further.md).
- **Run**: [examples/README.md](examples/README.md) lists every script with the chapter it belongs to.
- **Watch**: the [course site](https://genai.ayushchougula.in) plays the video lessons.

## The six documents

The guide is six documents, one per part. Each holds its chapters in order, numbered, so nothing about the reading order changed: chapter 20 is the fourth chapter of part 3 and its heading still says 20.

| Part | Chapters | Read it | Code | Videos |
| --- | --- | --- | --- | --- |
| 1. Foundations | 1-7 | [`docs/01-foundations.md`](docs/01-foundations.md) | [`examples/01-foundations/`](examples/01-foundations/) | 7 |
| 2. Going further | 8-18 | [`docs/02-going-further.md`](docs/02-going-further.md) | [`examples/02-going-further/`](examples/02-going-further/) | 9 |
| 3. In production | 19-31 | [`docs/03-in-production.md`](docs/03-in-production.md) | [`examples/03-in-production/`](examples/03-in-production/) | - |
| 4. Evaluation and safety | 32-39 | [`docs/04-evaluation-and-safety.md`](docs/04-evaluation-and-safety.md) | [`examples/04-evaluation-and-safety/`](examples/04-evaluation-and-safety/) | - |
| 5. December 2026 frontier | 40-47 | [`docs/05-frontier-2026.md`](docs/05-frontier-2026.md) | [`examples/05-frontier-2026/`](examples/05-frontier-2026/) | - |
| 6. January 2027 | 48-51 | [`docs/06-january-2027.md`](docs/06-january-2027.md) | [`examples/06-january-2027/`](examples/06-january-2027/) | - |

Chapter 20's text is in `docs/03-in-production.md` and its code is `examples/03-in-production/agentic_rag.py`.

### Chapter anchors

Every chapter keeps a stable anchor, `ch01` to `ch51`, on its heading, so a link to a chapter is the document plus the anchor:

- chapter 20: [`docs/03-in-production.md#ch20`](docs/03-in-production.md#ch20)
- chapter 7: [`docs/01-foundations.md#ch07`](docs/01-foundations.md#ch07)

The old per-chapter files (`docs/01-foundations/03-rag.md` and so on) no longer exist, so a link to one of those paths does not resolve. [docs/README.md](docs/README.md) lists every chapter with its link.

## How this repo is organised

| Folder | What is in it |
| --- | --- |
| [`docs/`](docs/README.md) | The six documents: 51 chapters, in reading order |
| [`examples/`](examples/README.md) | Runnable Python for the chapters, one folder per part |
| [`videos/`](videos/README.md) | One explainer video per chapter for chapters 1 to 16, with the scripts that built them |
| [`site/`](site/) | The course website. `python3 site/build_lessons.py` regenerates `site/lessons/` from `docs/` after you edit a document |

## Who this is for

- Students taking a GenAI or ML course who want a clear reference alongside lectures
- Developers who can code and want to add AI features to a project
- Anyone preparing for interviews or internships that involve LLMs

You only need basic programming knowledge (any language). The code examples use Python.

## Suggested path

Read the chapters in order the first time. Each one builds on the previous: prompting makes more sense once you know how generation works, RAG is a prompting technique at its core, agents combine tools with prompting, evaluation wraps around all of it, and fine-tuning builds on everything before it. Chapter 14 pulls everything together into one small project. Chapters 15 to 51 stand alone; read them any time after chapter 1, though chapter 17 assumes chapter 4's function calling, chapter 18 builds on chapter 1's tokens, chapter 19 assumes chapters 4 and 10, chapter 20 builds on chapters 3 and 9, chapter 21 needs chapters 4 and 12, chapter 22 needs chapters 4 and 10, chapter 23 needs chapters 10 and 19, chapter 24 builds on chapters 12 and 19, chapter 25 builds on chapter 5, and chapter 26 builds on chapters 10 and 22, chapter 27 builds on chapters 2 and 13, chapter 28 builds on chapters 8 and 23, chapter 29 builds on chapters 4 and 22, chapter 30 builds on chapters 12 and 26, chapter 31 builds on chapters 19 and 24, chapter 32 builds on chapters 3 and 25, chapter 33 builds on chapters 13 and 27, chapter 34 builds on chapters 22 and 25, chapter 35 builds on chapters 12 and 17, chapter 36 builds on chapter 4, chapter 37 builds on chapters 12 and 26, chapter 38 builds on chapters 12 and 31, and chapter 39 builds on chapters 25 and 32, chapter 40 builds on chapters 12 and 30, chapter 41 builds on chapters 28 and 34, chapter 42 builds on chapters 1 and 18, chapter 43 builds on chapters 26 and 37, chapter 44 builds on chapters 10 and 23, chapter 45 builds on chapters 11 and 18, chapter 46 builds on chapters 26 and 38, chapter 47 builds on chapters 37 and 38, chapter 48 builds on chapters 10 and 18, chapter 49 builds on chapters 18 and 44, chapter 50 builds on chapters 6 and 28, and chapter 51 builds on chapters 16 and 19. Chapter 8 is a dated snapshot of the current model landscape; read it any time after chapter 1 and check its sources for updates.

After reading, run the examples in [examples/](examples/) and modify them. Changing a working example teaches faster than reading another chapter.
