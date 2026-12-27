# 27. Structured outputs: schemas, strict mode and the repair loop

Chapter 2 said to ask for JSON and validate it in your program, and chapter 13 used that for extraction with a retry. This chapter is the version you ship. A schema on the request stops most malformed replies. It does not stop wrong data, and the gap between "valid JSON" and "correct record" is where production bugs live.

## What the request can promise

All three major APIs will now hold a response to a JSON Schema you send:

- **OpenAI**: `response_format` with `type: "json_schema"` and `strict: true` in Chat Completions, or `text.format` in the Responses API. The Python and JavaScript SDKs also take a Pydantic or Zod model and parse the reply into it. The documentation is careful about what this buys: it constrains completed, non-refusal output, and your application still has to handle refusals, incomplete responses, API errors, and any business rule the schema cannot express.
- **Anthropic**: `output_config.format` with `type: "json_schema"`. The schema applies to Claude's direct output, not to tool calls, tool results or thinking, so a model can reason freely and still end with structured text. Strict tool use is a separate switch on the tool definition, for validating tool names and inputs.
- **Gemini**: a response format with `mime_type: "application/json"` and your schema, with SDK helpers that accept Pydantic and Zod models.

That is a real improvement over "please reply in JSON", and it is still not a guarantee about the content. A schema says a number is a number. It cannot say the number is the invoice total rather than a line item.

## Write the schema for the checker, not for the model

Four habits decide whether the schema earns its place:

1. **Make every field required.** An optional field is a field the model can leave out and your code can read as `None` three functions later. If a value is genuinely unknown, require the key and allow an explicit `"unknown"` enum, or a `null`.
2. **Close the object.** `additionalProperties: false` turns an invented field into an error you see instead of data you ignore. Most strict modes require it anyway.
3. **Use enums for closed sets**, not free strings. `"INR" | "USD" | "EUR"` catches a currency the model made up; a plain string does not.
4. **Keep it shallow.** Deep nesting produces errors whose paths are hard to read and repairs that fix the wrong level. Two levels is usually enough for extraction.

Put the reasoning field before the answer field when you want both, the way chapter 2 described: `"reasoning"` then `"vendor"`, `"total"`. The model fills them in order, so the reasoning is written before the answer exists.

## Three layers of checking

The mistake that survives a strict schema is treating it as the only check. There are three layers, and each catches something the one above cannot:

| Layer | Catches | Example |
| --- | --- | --- |
| Schema, enforced by the API | Missing fields, wrong types, invented fields | `total` arrives as `"1205"` |
| Validation in your code | Anything the API's subset does not cover, and anything you do not trust it to enforce | a date that matches the pattern but is not a real date |
| Business rules | Data that is well formed and wrong | line items sum to 1,145, the total says 1,205 |

The third layer is the one people skip. It is also the only layer that knows what the numbers mean. `examples/03-in-production/schema_guard.py` keeps the three apart: a small validator for the schema, a `check_totals` function for the arithmetic, and a loop that runs both.

## The repair loop, done properly

When a check fails, send the errors back, not a vague "try again". A message that names the field and the problem gets a correct second attempt most of the time:

```
$.currency: required field is missing
$.total: line items sum to 1145.00 but total says 1205.00
```

Three rules make the loop safe:

- **Cap the attempts.** Two repairs is usually enough. A model that has failed the same check three times is not going to fix it, and each attempt costs tokens.
- **Feed the actual errors.** Paths and expected values, the same strings your validator produced. Do not paraphrase them into prose.
- **Refuse when it runs out.** Return an explicit failure with the last errors, and let the caller decide: a human review queue, a fallback model (chapter 28), or a hard error. Passing the last plausible object downstream is how a wrong invoice total reaches an accounts system.

A refusal is a result, not an exception. When the model declines on safety grounds, the API marks it as a refusal rather than returning text, so handle that branch explicitly instead of parsing an empty string.

## What the schema still cannot do

- **Cross-field rules.** "If currency is INR then total must be in rupees" is a business rule. Write it in code.
- **Arithmetic.** No schema adds your line items. Check the sum.
- **Grounding.** A schema-valid record can still be invented. Chapter 20's citation habit is the fix: keep the quote each field came from, and check the quote is in the source.
- **Dates as dates.** A pattern catches the format, not February 30. Parse it.

## Try it

`examples/03-in-production/schema_guard.py` runs offline. It defines an invoice schema with a nested line-item array and shows the three failure kinds in order. First a reply with `currency` missing is repaired on the second attempt, with the model told `$.currency: required field is missing`. Then a reply whose line items sum to 1,145 while `total` says 1,205 passes every schema check and is caught by the business rule, which reports `line items sum to 1145.00 but total says 1205.00`. Last, a run that never becomes valid: three attempts, then `ok: False` with the last errors attached and no value passed on.

## Check yourself

1. The API enforces your schema. Name two things that can still be wrong with the record it returns.
2. Why does the repair message carry the validator's own error strings instead of "that was not valid JSON"?
3. Your extractor has run out of attempts. What should it return, and what should the caller do with it?

## Sources (checked 19 December 2026)

- OpenAI, "Structured model outputs": schema-constrained output, `strict: true` with `json_schema`, refusals detectable, the list of what the application still has to handle (platform.openai.com/docs/guides/structured-outputs)
- Anthropic, "Structured outputs": `output_config.format` with `type: json_schema`, schema applying to direct output only, strict tool use as a separate feature (platform.claude.com/docs/en/build-with-claude/structured-outputs)
- Gemini API, "Structured outputs": response schema and `application/json` mime type, Pydantic and Zod helpers (ai.google.dev/gemini-api/docs/structured-output)
