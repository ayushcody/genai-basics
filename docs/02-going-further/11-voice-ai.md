# 11. Voice AI: speech in, speech out

Chapters 1 to 10 treat the model as text in, text out. A voice agent wraps that text model in two more models and a lot of timing. This chapter explains the pieces and why latency, not accuracy, is usually the hard part.

## The three-stage pipeline

Most phone agents follow the same loop:

1. **Speech to text (STT, also called ASR).** Audio from the caller is turned into text, usually streamed in small chunks so partial words arrive while the caller is still talking.
2. **The language model.** The text goes to an LLM with the conversation so far, a system prompt, and optionally tools (book an appointment, look up an order). It returns the reply text.
3. **Text to speech (TTS).** The reply is turned into audio and played back, ideally starting before the whole reply has been generated.

A cheaper-to-reason-about alternative exists: speech-to-speech models that take audio in and return audio out. They can feel more natural, but you get less control over each stage, so many production systems still use the three-stage pipeline.

## Why latency decides everything

In human conversation the gap between one person finishing and the other starting is typically a fraction of a second. If your agent takes two seconds to answer, callers talk over it, repeat themselves, or hang up.

The delay a caller feels is the sum of several steps:

- waiting to be sure the caller has finished speaking (end-of-turn detection)
- the last STT chunk finishing
- the LLM producing its first tokens
- TTS producing its first audio
- network hops between all of these

You cannot fix this by making one stage fast. You budget it. `examples/02-going-further/voice_latency.py` adds up a budget for you so you can see which stage dominates before you optimise the wrong one.

## Streaming is not optional

Do not wait for each stage to finish. Stream everything:

- STT emits partial transcripts.
- The LLM streams tokens. Start TTS as soon as you have the first full sentence, not the whole reply.
- TTS streams audio back in chunks.

This is the same idea as streaming in chapter 10, with a much tighter deadline.

## Knowing when the caller has finished

Detecting the end of a turn is a real design decision.

- **Silence threshold:** treat N milliseconds of silence as the end of a turn. Simple. Too short and you cut people off mid-thought; too long and every answer feels slow.
- **Voice activity detection (VAD):** a small model or an energy check decides whether each audio frame contains speech. It feeds the silence logic.
- **Semantic end-of-turn:** use the transcript too. "My number is nine eight seven" is probably not finished; "Yes, that works" probably is.

`examples/02-going-further/voice_latency.py` includes a minimal silence-based end-of-turn detector over frame energies so you can see the threshold trade-off with numbers.

## Interruptions (barge-in)

Callers interrupt. When speech is detected while the agent is talking, the agent should stop playing audio immediately, drop the rest of its queued reply, and treat the new speech as the next turn. Remember what was actually spoken before the cut, not what the model planned to say.

## Voice-specific prompting

- Keep replies short. A paragraph that reads fine on screen is a monologue on the phone.
- Write for the ear: no bullet lists, no markdown, spell out how to read numbers, dates and codes.
- Confirm before acting. Speech recognition makes mistakes, especially with names, numbers and noisy lines, so read back details ("Tuesday at 4 pm, correct?") and wait for a clear yes before booking anything or changing data.
- Plan for a bad line. Have a fallback such as asking the caller to repeat, or offering to send a message instead.

## Accents, languages and code-switching

Recognition quality varies a lot by language and accent, and callers in many regions mix languages inside one sentence. Test with real recordings from your callers, not clean studio audio. Measure word error rate per language, and check that names, numbers and domain words come through. Choose STT and TTS providers by testing them on your own audio.

## Telephony basics

Phone audio is narrow-band and compressed, so models trained on clean audio can do worse on a call. Calls arrive through a telephony provider that connects the phone network to your server, usually over a WebSocket stream of audio frames. Plan for dropped calls, silence, and callers who never speak.

## Evaluate what you ship

Chapter 5 applies here, with extra steps:

- Keep a set of recorded or synthetic calls and score each one for task success (did the booking get made correctly?), not only transcript accuracy.
- Log per-turn latency for each stage, so you can find the slow one.
- Review real call logs. They show failures you will not think of in advance: noise, interruptions, unusual phrasing.

## Try it

`examples/02-going-further/voice_latency.py` runs offline with no keys. Change the stage numbers and the silence threshold and watch the total move.

## Check yourself

1. Why does streaming the LLM output into TTS matter more for voice than for a chat window?
2. What goes wrong if the end-of-turn silence threshold is too short? Too long?
3. Why should a voice agent read back a booking before confirming it?
