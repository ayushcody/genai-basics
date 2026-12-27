# 18. Running models yourself: open weights, quantization and fit

Every chapter so far called a hosted model. You can also download the weights and run them on hardware you own. This chapter is about when that is the right call, and the arithmetic that tells you whether it will fit before you spend an evening downloading something your machine cannot load.

## Why bother

- **Cost**: a GPU you already have is free at the margin. An API call is not.
- **Privacy**: the text never leaves the machine. For medical notes, student records or client code, that settles the question.
- **Offline and rate-limit free**: a machine with no network still answers.
- **Control**: you pick the quantization, the context size, the chat template.
- **Learning**: watching a model load, fill its cache and slow to a crawl when context spills to system RAM teaches more about inference than any diagram.

The honest other side: open weights of a given size are usually behind the frontier models of the same month, and a laptop is not a data centre. Use a hosted model when quality is the binding constraint.

## Weights, not source

"Open weights" means the trained parameters are downloadable. It usually does not mean the training data or the full recipe is. You can run the model and fine-tune it; you cannot necessarily reproduce it. Read the licence before shipping anything built on one, because they differ on commercial use.

## The engines

- **llama.cpp** is the engine: a C/C++ implementation with command line tools, plus `llama-server`, which serves a GGUF file with an HTTP API that speaks the OpenAI chat, responses and embeddings shapes.
- **Ollama** wraps llama.cpp and adds a model library, short names, a desktop app and model loading management. Two commands and you are chatting.
- **vLLM** serves many concurrent requests on GPUs, with paged attention and multi-GPU parallelism. Its own documentation describes its GGUF support as experimental, so plan on a different weight format when you move to it.

Start with Ollama when you want a model running quickly. Move to `llama-server` when you need a specific quantization, a KV cache setting or several users on one card. Move to vLLM when the KV cache for your concurrency is what the GPU cannot hold.

## Quantization: fewer bits per weight

A model's file size is roughly its parameter count times the bits per weight, divided by eight. An 8-billion-parameter model at 16 bits is about 16 GB before anything else is counted.

Quantization stores the same weights in fewer bits. The file shrinks, each token reads fewer bytes, and decoding gets faster because generation is limited by memory bandwidth rather than arithmetic. Quality drops a little.

The GGUF names you will see:

- `Q4_K_M`: the usual default. Four-bit blocks with a few sensitive tensors kept at higher precision, close enough to full precision for most work.
- `Q5_K_M`, `Q6_K`: more bits, more memory, marginally better.
- `Q8_0`: near lossless, about half the size of a 16-bit file.

The speed trade is measurable. llama.cpp's own quantize documentation benchmarks an 8-billion-parameter model generating at about 72 tokens per second at `Q4_K_M` and about 29 at `F16` on the same machine, which it does not name. Treat the ratio as the lesson and the numbers as that machine's.

## The arithmetic that decides everything

Two numbers decide whether a model fits:

1. **Weights**: essentially the size of the GGUF file. A `Q4_K_M` 8-billion-parameter model is around 5 GB.
2. **KV cache**: the memory holding attention keys and values for every token in context.

For the cache, one token costs:

    bytes = 2 × layers × kv_heads × head_dim × bytes_per_element

The 2 is for keys and values. `kv_heads` is the number of key-value heads, which is smaller than the attention head count on any model using grouped-query attention. At 16 bits each element is 2 bytes; a `q8_0` cache halves it.

Worked example, using a published model config of 36 layers, 8 key-value heads, head dimension 128 and a 40,960-token context:

    2 × 36 × 8 × 128 × 40,960 × 2 bytes = 5.6 GiB

Add 4.7 GiB of `Q4_K_M` weights and the floor is about 10.3 GiB before any overhead. That is the number to compare with your card, not the download size.

Then multiply by concurrency, because the two servers treat parallel requests differently. Ollama sizes each slot for the full context, so four slots at that context is four times the cache. `llama-server` can share one KV pool across slots, so the same four users cost less. That difference is often the difference between a 24 GB card and a 48 GB one.

## When it does not fit

- **It loads, then crawls.** The model spilled to system RAM, so the weights sit on the CPU and every token is slow. Ollama's `ollama ps` shows the split as `100% GPU` or something like `48%/52% CPU/GPU`.
- **It refuses to load.** Reduce the context first, then the quantization. Context is usually the cheaper thing to give up.
- **The answers are nonsense.** Usually a wrong chat template rather than a wrong model. Use the template the model card ships with.
- **Quality is worse than expected.** You may have quantized past what the task tolerates, or picked a model too small for the job. Run the same prompts you would run against an API model.

## Try it

`examples/02-going-further/local_model_fit.py` turns this chapter into a calculator: give it a weight size, layers, key-value heads and a context length, and it reports the weights, the KV cache and the floor for one user and for several, then says which of a few cards it fits. It uses the formula above plus a stated overhead allowance, needs no dependencies and no GPU, and reproduces the worked example above.

## Check yourself

1. Why does a smaller quantization decode faster, and not just use less memory?
2. Which number tells you whether a model fits: the file size, or the file size plus the KV cache?
3. Four users need to share one card. What do you change first, and what does that cost?

## Sources (checked 11 December 2026)

- "llama.cpp vs Ollama: which should you use to run local LLMs?", dev.to, 9 December 2026: the engines and their defaults, GGUF quant types, the quantize benchmark, the worked memory example and the `ollama ps` output (dev.to/viswaretas_kotra/llamacpp-vs-ollama-which-should-you-use-to-run-local-llms-opk)
- llama.cpp server and quantize documentation, and the Ollama FAQ, import and context-length documentation, as summarised in that comparison and checked 9 December 2026
