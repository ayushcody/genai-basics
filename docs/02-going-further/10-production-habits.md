# 10. Production habits: cost, latency and failure

A demo works once. A product works every day, for many users, when the API is slow or down. This chapter covers the habits that close that gap.

## Tokens are your unit of cost and speed

Providers bill by tokens (chapter 1). Both input and output count, and output is usually priced higher. Latency also grows with output length, since the model generates one token at a time.

Practical consequences:

- Send only the context the model needs. Ten retrieved chunks cost more than three, and extra context can distract the model.
- Ask for short output when short is enough ("answer in one sentence", or a JSON schema with a few fields).
- Cap output with the maximum-tokens setting so a runaway answer cannot surprise you.
- Check current prices on the provider's pricing page. They change often, so never hardcode them into your reasoning.

## Stream long answers

Streaming returns tokens as they are generated. Total time is the same, but the user sees the first words quickly, which feels much faster in a chat interface.

## Expect failures

Calls to model APIs fail for ordinary reasons: rate limits, timeouts, temporary server errors. Your code should assume this.

- **Retry** transient errors (rate limit, timeout, 5xx). Do not retry errors that will never succeed, such as an invalid request or a bad API key.
- **Back off** between retries: wait longer each time (1s, 2s, 4s) and add a little random jitter so many clients do not retry at the same moment.
- **Limit attempts.** After a few tries, fail clearly instead of looping forever.
- **Set a timeout** on every call.

## Cache what repeats

If the same prompt will recur, store the answer and skip the call. Exact-match caching is simple and safe. Some providers also offer prompt caching for a long repeated prefix; check your provider's documentation for how it works and what it costs.

## Log what you need to debug

Log the prompt version, model name, token counts, latency and outcome for each call. Do not log secrets or personal data you do not need. When quality drops, these logs tell you whether the prompt, the model or the data changed (chapter 5).

## Keep keys safe

- Keep API keys in environment variables, never in code or a public repo.
- Never put a key in front-end code that users can open.
- Give each project its own key so one leak can be revoked alone.

## Try it

`examples/02-going-further/retry_with_backoff.py` is a small, dependency-free wrapper that retries a function with exponential backoff and jitter, retries only the errors you mark as transient, and gives up after a fixed number of attempts. Run `python test_examples.py` to see it tested against a function that fails a set number of times.

## Check yourself

1. Why does a longer answer take longer to arrive?
2. Which of these should be retried: a 429 rate limit, a 401 bad key, a timeout?
3. What would you log to find out why answers got worse last week?
