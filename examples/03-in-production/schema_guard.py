"""Structured output you can trust: a schema, a validator and a repair loop.

Runs offline, no dependencies:

    python schema_guard.py

Asking a model for JSON gets you JSON most of the time. It does not get you
correct data: a field goes missing, an extra one appears, a number arrives as
a string, or every field is filled and the arithmetic is wrong. So the schema
goes on the request and the checks go in your code, and a failed check goes
back to the model once or twice before you give up.
"""

import json
import re

INVOICE_SCHEMA = {
    "type": "object",
    "required": ["vendor", "total", "currency", "due_date", "line_items"],
    "additionalProperties": False,
    "properties": {
        "vendor": {"type": "string"},
        "total": {"type": "number"},
        "currency": {"type": "string", "enum": ["INR", "USD", "EUR"]},
        "due_date": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
        "line_items": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["description", "amount"],
                "additionalProperties": False,
                "properties": {
                    "description": {"type": "string"},
                    "amount": {"type": "number"},
                },
            },
        },
    },
}

PY_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "number": (int, float),
    "integer": int,
    "boolean": bool,
}


def validate(value, schema, path="$"):
    """Return a list of problems, each with the path to the field. Empty is good."""
    errors = []
    expected = schema.get("type")
    if expected:
        ok = isinstance(value, PY_TYPES[expected])
        if expected in ("number", "integer") and isinstance(value, bool):
            ok = False
        if not ok:
            return ["%s: expected %s, got %s" % (path, expected, type(value).__name__)]

    if "enum" in schema and value not in schema["enum"]:
        errors.append("%s: %r is not one of %s" % (path, value, schema["enum"]))
    if "pattern" in schema and isinstance(value, str):
        if not re.search(schema["pattern"], value):
            errors.append("%s: %r does not match %s" % (path, value, schema["pattern"]))

    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append("%s.%s: required field is missing" % (path, key))
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append("%s.%s: unexpected field" % (path, key))
        for key, sub in props.items():
            if key in value:
                errors.extend(validate(value[key], sub, "%s.%s" % (path, key)))

    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append("%s: needs at least %d item(s)" % (path, schema["minItems"]))
        if "items" in schema:
            for i, item in enumerate(value):
                errors.extend(validate(item, schema["items"], "%s[%d]" % (path, i)))

    return errors


def strict(schema):
    """Every property required, nothing extra allowed, all the way down.

    This is the shape the strict modes of the hosted APIs want, and it is also
    the shape that catches the most: an optional field is a field the model can
    quietly leave out and your code can quietly read as None.
    """
    out = dict(schema)
    if out.get("type") == "object" or "properties" in out:
        props = {k: strict(v) for k, v in out.get("properties", {}).items()}
        out["properties"] = props
        out["required"] = list(props)
        out["additionalProperties"] = False
    if "items" in out:
        out["items"] = strict(out["items"])
    return out


def parse_json(text):
    """Read JSON out of a reply, with or without a fenced code block."""
    if not isinstance(text, str):
        raise ValueError("reply is not text")
    body = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", body, re.S)
    if fence:
        body = fence.group(1).strip()
    start, end = body.find("{"), body.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("no JSON object in the reply")
    try:
        return json.loads(body[start:end + 1])
    except json.JSONDecodeError as exc:
        raise ValueError("invalid JSON: %s" % exc)


def check_totals(value):
    """A rule no JSON schema can express: the arithmetic has to agree."""
    if not isinstance(value, dict):
        return []
    items = value.get("line_items")
    total = value.get("total")
    if not isinstance(items, list) or not isinstance(total, (int, float)):
        return []
    amounts = [i.get("amount") for i in items if isinstance(i, dict)]
    if any(not isinstance(a, (int, float)) for a in amounts):
        return []
    summed = round(sum(amounts), 2)
    if abs(summed - float(total)) > 0.01:
        return ["$.total: line items sum to %.2f but total says %.2f" % (summed, total)]
    return []


def extract(document, model, schema=INVOICE_SCHEMA, checks=(check_totals,), max_attempts=3):
    """Ask, parse, validate, and hand the errors back. Stop when clean or out of tries."""
    errors = []
    for attempt in range(1, max_attempts + 1):
        raw = model(document, schema, errors)
        try:
            value = parse_json(raw)
        except ValueError as exc:
            errors = ["$: %s" % exc]
            continue
        errors = validate(value, schema)
        for check in checks:
            errors.extend(check(value))
        if not errors:
            return {"ok": True, "value": value, "attempts": attempt}
    return {"ok": False, "value": None, "attempts": max_attempts, "errors": errors}


class ScriptedModel:
    """Stands in for the model: one canned reply per attempt, and a prompt log."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.prompts = []

    def __call__(self, document, schema, errors):
        self.prompts.append({
            "document_chars": len(document),
            "schema_fields": sorted(schema.get("properties", {})),
            "feedback": list(errors),
        })
        if not self.replies:
            return ""
        return self.replies.pop(0)


DOC = """Invoice from Northwind Paper. Two items: 40 reams A4 at 24.50 each,
and 12 boxes of envelopes at 18.75 each. Total 1,205.00 USD. Due 2026-12-15."""

GOOD = json.dumps({
    "vendor": "Northwind Paper",
    "total": 1205.0,
    "currency": "USD",
    "due_date": "2026-12-15",
    "line_items": [
        {"description": "40 reams A4", "amount": 980.0},
        {"description": "12 boxes envelopes", "amount": 225.0},
    ],
})

MISSING_CURRENCY = json.dumps({
    "vendor": "Northwind Paper",
    "total": 1205.0,
    "due_date": "2026-12-15",
    "line_items": [
        {"description": "40 reams A4", "amount": 980.0},
        {"description": "12 boxes envelopes", "amount": 225.0},
    ],
})

BAD_ARITHMETIC = json.dumps({
    "vendor": "Northwind Paper",
    "total": 1205.0,
    "currency": "USD",
    "due_date": "2026-12-15",
    "line_items": [
        {"description": "40 reams A4", "amount": 980.0},
        {"description": "12 boxes envelopes", "amount": 165.0},
    ],
})

FUZZY_DATE = json.dumps({
    "vendor": "Northwind Paper",
    "total": 1205.0,
    "currency": "USD",
    "due_date": "15 December 2026",
    "line_items": [
        {"description": "40 reams A4", "amount": 980.0},
        {"description": "12 boxes envelopes", "amount": 225.0},
    ],
})


def demo():
    print("Strict schema: every field required, nothing extra")
    strict_schema = strict(INVOICE_SCHEMA)
    print("  line_items required:", strict_schema["properties"]["line_items"]["items"]["required"])
    print()

    print("A field missing, then fixed on the second attempt")
    model = ScriptedModel(["```json\n" + MISSING_CURRENCY + "\n```", GOOD])
    result = extract(DOC, model)
    print("  ok:", result["ok"], "attempts:", result["attempts"])
    print("  what the model was told on attempt 2:", model.prompts[1]["feedback"])
    print()

    print("Schema clean but the arithmetic wrong: still caught")
    model = ScriptedModel([BAD_ARITHMETIC, GOOD])
    result = extract(DOC, model)
    print("  ok:", result["ok"], "attempts:", result["attempts"])
    print("  feedback:", model.prompts[1]["feedback"])
    print()

    print("A date in the wrong format is a schema error, not a business rule")
    model = ScriptedModel([FUZZY_DATE, GOOD])
    result = extract(DOC, model)
    print("  ok:", result["ok"], "attempts:", result["attempts"])
    print("  feedback:", model.prompts[1]["feedback"])
    print()

    print("Never gets it right: refuse instead of passing junk downstream")
    model = ScriptedModel([MISSING_CURRENCY, BAD_ARITHMETIC, "I could not read this invoice."])
    result = extract(DOC, model)
    print("  ok:", result["ok"], "attempts:", result["attempts"])
    print("  last errors:", result["errors"])
    print("  value passed on:", result["value"])


if __name__ == "__main__":
    demo()
