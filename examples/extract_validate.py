"""Extract, validate, retry: the document extraction loop from chapter 13.

The model reads a document and returns JSON. Your code decides what is
trusted: it checks required fields, date format and that line items add up.
If validation fails, the errors go back to the model once. If it still fails,
the document goes to a human.

Runs offline: `call_model` is a parameter, so tests (and this demo) use a
fake model instead of a real API.
"""
import json
from datetime import date

REQUIRED = ("vendor", "invoice_date", "items", "total")


def validate(data):
    """Return a list of problems. An empty list means the data passed."""
    errors = []
    for key in REQUIRED:
        if key not in data:
            errors.append(f"missing field: {key}")
    if errors:
        return errors
    try:
        date.fromisoformat(data["invoice_date"])
    except (TypeError, ValueError):
        errors.append("invoice_date must be YYYY-MM-DD")
    try:
        items_sum = round(sum(float(i["amount"]) for i in data["items"]), 2)
        if items_sum != round(float(data["total"]), 2):
            errors.append(f"items add up to {items_sum} but total is {data['total']}")
    except (KeyError, TypeError, ValueError):
        errors.append("each item needs a numeric amount, and total must be a number")
    return errors


def extract(document, call_model, max_retries=1):
    """Return (data, errors). errors is empty on success; otherwise route to a human."""
    prompt = f"Return JSON with {', '.join(REQUIRED)} for this document:\n{document}"
    errors = []
    for _ in range(max_retries + 1):
        raw = call_model(prompt)
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            errors = ["reply was not valid JSON"]
        else:
            errors = validate(data)
            if not errors:
                return data, []
        prompt = (
            f"{prompt}\n\nYour last answer had these problems: {'; '.join(errors)}. "
            "Return corrected JSON only."
        )
    return None, errors


if __name__ == "__main__":
    replies = iter([
        '{"vendor": "Acme", "invoice_date": "2026-12-01", "items": [{"amount": 40}, {"amount": 10}], "total": 60}',
        '{"vendor": "Acme", "invoice_date": "2026-12-01", "items": [{"amount": 40}, {"amount": 10}], "total": 50}',
    ])
    result, problems = extract("(invoice text here)", lambda _prompt: next(replies))
    print("result:", result)
    print("problems:", problems)
