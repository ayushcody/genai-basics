# 7. Glossary and further resources

## Glossary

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

## Further resources

### Interactive and official docs

- OpenAI API docs and cookbook: practical patterns for prompting, function calling, and evals (platform.openai.com/docs, cookbook.openai.com)
- Google AI for Developers: Gemini API quickstarts and guides (ai.google.dev)
- Anthropic docs: Claude prompting guides and tool use (docs.anthropic.com)
- Prompting Guide: community reference of prompting techniques with examples (promptingguide.ai)

### Courses

- Hugging Face NLP course: free, hands-on transformers course (huggingface.co/learn/nlp-course)
- DeepLearning.AI short courses: focused one-to-two-hour courses on RAG, agents, and evals (deeplearning.ai/short-courses)

### Foundational reading

- "Attention Is All You Need" (Vaswani et al., 2017): the transformer architecture modern LLMs are built on (arxiv.org/abs/1706.03762)
- "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models" (Wei et al., 2022): the reasoning-before-answer technique from chapter 2 (arxiv.org/abs/2201.11903)
- "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (Lewis et al., 2020): the original RAG paper behind chapter 3 (arxiv.org/abs/2005.11401)
- "ReAct: Synergizing Reasoning and Acting in Language Models" (Yao et al., 2022): the think-act-observe agent loop from chapter 4 (arxiv.org/abs/2210.03629)
- "Training Language Models to Follow Instructions with Human Feedback" (Ouyang et al., 2022): instruction tuning and RLHF from chapter 1 (arxiv.org/abs/2203.02155)
- "The Curious Case of Neural Text Degeneration" (Holtzman et al., 2019): nucleus sampling (top-p) from chapter 1 (arxiv.org/abs/1904.09751)
- "BLEU" (Papineni et al., 2002, aclanthology.org/P02-1040) and "ROUGE" (Lin, 2004, aclanthology.org/W04-1013): the classic text-overlap metrics mentioned in chapter 5
- 3Blue1Brown's neural network and transformer videos: the clearest visual explanation of what is inside the model

### Tools worth knowing

- RAGAS: RAG evaluation metrics (docs.ragas.io)
- LangChain and LlamaIndex: orchestration and retrieval frameworks
- OpenAI Agents SDK and Google ADK: agent loops with tool use
- Model Context Protocol (MCP): open standard for connecting models to tools and data; see chapters 8 and 17 (modelcontextprotocol.io)

Pick one resource and build something small with it. Reading about RAG teaches less than one afternoon of making retrieval fail and fixing it.
