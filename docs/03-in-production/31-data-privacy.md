# 31. Data privacy in LLM apps: what leaves, what stays, what you delete

Every chapter before this one sent data somewhere. This one is about that data: what leaves your application, how long the provider keeps it, what your own logs hold, and how you delete something when a user asks you to. It is the least glamorous part of building with models and the one that turns into an incident.

## Know what actually leaves

Write the list before you write the code. For a typical RAG assistant it looks like this:

- the user's message and whatever the application adds to it
- the retrieved chunks, verbatim
- attachments: PDFs, images, spreadsheets
- tool results, which can contain anything your internal tools can read
- the conversation history, resent on every turn
- traces and logs, which often contain the first four by accident

Each of those is a disclosure to a third party. The question is not whether it happens, it is whether every item on the list had to be there. Chapter 19's context budget is the same exercise with a different goal: send less because it is cheaper, and send less because it is safer.

## What the provider does with it

This is worth checking on the page for the model you actually use, because it differs by provider and by tier:

- **OpenAI**: API data is not used to train or improve models since March 1, 2023 unless you opt in. Abuse monitoring logs are kept for up to 30 days by default. Zero Data Retention and Modified Abuse Monitoring exist but need approval and change endpoint behaviour. The `store` parameter controls whether a response is kept as application state, and data residency options exist for regional storage.
- **Google**: on the Gemini API pricing page, each paid model lists whether its input is used to improve products, and for the Gemini 4 paid tiers the answer is no. The free tier is a different answer for some models. Read the row for your model rather than the marketing page.
- **Anthropic**: the console documents its own retention and commercial terms per plan, and a zero data retention option exists with conditions.
- **MCP servers and third-party tools are separate services.** Data you send through a remote MCP server is subject to that server's policy, not your model provider's. Chapter 17 covers the trust question; the privacy question is the same one.

None of this is stable. Put the check in your release checklist next to the model name (chapter 8), because a provider changing a default is a change to your compliance posture that no code review will catch.

## Send less: allowlist, then redact

Two habits do most of the work.

**Allowlist the fields.** Build the payload from a list of fields the task needs, not by deleting the ones you remember to delete. `examples/03-in-production/privacy_pipeline.py` keeps `ticket_text` and `order_id` and drops the customer's name, tier and internal note, and it reports what it dropped so the drop is visible in review.

**Send placeholders, keep the mapping.** Replace emails, phone numbers, card numbers and account ids with tokens (`<EMAIL_1>`, `<CARD_1>`), send the tokens, and restore the real values in the reply. The model never sees the identifier and the user never sees a token. Two details: match the card numbers by checksum (Luhn) so order ids are not redacted, and reuse the same token for the same value so the model can still tell that two mentions are the same person.

Redaction is not anonymisation. A name plus a date plus a city can identify someone, and a token map in your own database is still personal data. If the point is to make data non-personal, that is a harder problem than a regex.

## Logs are the leak nobody watches

Application logs, traces (chapter 22) and evaluation datasets all copy content by default. The rule that works: log the shape, not the content. Action, ids, token counts, durations, error types, a hash of the content when you need to match records. Never the prompt.

`examples/03-in-production/privacy_pipeline.py` writes an event with the action, a character count and a truncated SHA-1 of the text, then asserts the email address is not in the serialised log. That assertion is worth keeping as a test: it fails the day someone adds `request_body` to the log call.

## Deletion has to reach everywhere

A user asks you to delete their data. The row in your database is the easy part. The list is longer:

- the vector store, which holds their document as embeddings and often as raw chunk text
- the memory store, including superseded entries kept for history (chapter 24)
- prompt caches, where their prefix may sit for minutes or hours (chapter 23)
- evaluation sets and traces you kept to debug
- backups, which have their own schedule
- every third-party tool the data was sent to

Write the deletion path once, run it in a test, and give it a receipt: what was deleted, where, and when. A deletion you cannot demonstrate is a promise.

## A retention schedule you can show someone

Decide a number of days per data class and enforce it with a job, not a policy document. Content rows expire; audit rows do not, because "a refund happened" is not personal data while "Priya asked for a refund" is. The example keeps an audit row and purges the ticket body after 30 days.

## The legal frame, briefly

Most privacy law, including the GDPR in Europe and India's Digital Personal Data Protection Act, 2023, comes down to a few questions a builder can answer in a page: what personal data you process, why, on what basis, where it goes, how long you keep it, who can see it, and how someone gets it deleted or corrected. If you cannot answer one of them, that is the gap to close before launch, not after. This chapter is not legal advice; if you handle health, financial or children's data, get a real review.

## One more risk, because it is the same data

Private data plus untrusted content is an exfiltration path. An agent with access to your customers' records that also reads a web page, an email, or a tool description (chapter 17) can be steered into sending those records somewhere. Chapter 12's rule, treat retrieved content as data and never as instructions, is a privacy control as much as a security one.

## Try it

`examples/03-in-production/privacy_pipeline.py` runs offline. It redacts an email, an Indian mobile number and a card number that passes Luhn while leaving an order id alone, restores the real values in the model's reply, drops three fields that were not on the allowlist, logs an event with no content in it, and purges a 45-day-old ticket while keeping the audit row.

## Check yourself

1. List four places a user's document can end up in a RAG app beyond your primary database.
2. Why is a token map in your own store still personal data?
3. Your provider announces a change to its default retention. Which of your systems needs to know, and how would you find out?

## Sources (checked 19 December 2026)

- OpenAI, "Data controls in the OpenAI platform": API data not used for training since March 1, 2023 unless opted in, 30-day default abuse monitoring retention, Zero Data Retention and Modified Abuse Monitoring, the `store` parameter, data residency, third-party MCP server policies (platform.openai.com/docs/guides/your-data)
- Gemini API pricing page: per-model "used to improve our products" rows, free tier versus paid tier (ai.google.dev/gemini-api/docs/pricing)
