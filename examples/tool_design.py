"""Designing tools an agent can use: a linter, and a selection score.

Runs offline, no dependencies:

    python tool_design.py

A tool definition is an interface for a model, not for a person. The model
never reads your docs page; it reads the name, the description, the parameter
schema and the error text. This script lints a catalog for the mistakes that
cost tool calls, then measures whether the model picks the right tool from a
vague catalog against a careful one.
"""

import re

STOPWORDS = set("""a an the my me i is are was were be been being of for to in on at
with and or if then than that this it its please can could would should do does did
have has had get got want need from by as your you we us our""".split())

VAGUE_NAMES = {"manage", "process", "handle", "do", "run", "execute", "lookup",
               "notify", "transfer", "update", "options", "request", "data"}

GENERIC_PARAMS = {"", "options", "data", "input", "value", "the value", "params",
                  "extra", "args", "configuration"}

# --- a vague catalog: what a tool looks like when nobody thought about the model

VAGUE_CATALOG = [
    {"name": "manage_orders", "description": "Handles order operations.",
     "params": {"options": {"type": "object", "description": "Options"}}},
    {"name": "process", "description": "Process a request.",
     "params": {"data": {"type": "object", "description": "Data"}}},
    {"name": "lookup", "description": "Look up data.",
     "params": {"value": {"type": "string", "description": "Value"}}},
    {"name": "notify", "description": "Send a notification.",
     "params": {"data": {"type": "object", "description": "Data"}}},
    {"name": "transfer", "description": "Transfer the conversation.",
     "params": {"options": {"type": "object", "description": "Options"}}},
]

# --- a careful catalog: same five capabilities, written for the reader that uses them

GOOD_CATALOG = [
    {"name": "find_order",
     "description": ("Look up one order by its id. Use when the customer asks where an "
                     "order is, what it contains, or when it was delivered. Do not use for "
                     "money back: that is refund_order."),
     "params": {"order_id": {"type": "string", "description": "The order id, digits only, e.g. 4471"}},
     "returns": "order status, items, delivery date, tracking link",
     "errors": ["not_found: no order with that id", "forbidden: order belongs to another customer"]},
    {"name": "refund_order",
     "description": ("Refund a whole or partial order. Use only after the customer has said "
                     "they want money back. Use when the customer says the item was broken, "
                     "wrong or late. Do not use to look up an order; use find_order."),
     "params": {"order_id": {"type": "string", "description": "The order id, digits only"},
                "amount": {"type": "integer", "description": "Amount in paise; omit for a full refund"},
                "reason": {"type": "string", "description": "Why, in the customer's words"}},
     "returns": "refund id, amount, expected credit date",
     "errors": ["not_refundable: outside the 15 day window", "over_limit: above 5000 rupees needs approval"]},
    {"name": "check_stock",
     "description": ("Check how many units of a product are in stock. Use when the customer "
                     "asks whether something is available. Do not use for delivery dates."),
     "params": {"product": {"type": "string", "description": "Product name as the customer said it"},
                "limit": {"type": "integer", "description": "Max rows to return, default 5"}},
     "returns": "product name, units available, warehouse",
     "errors": ["unknown_product: no match, ask the customer to rephrase"]},
    {"name": "send_invoice",
     "description": ("Resend the invoice for an order to the customer's registered email. Use "
                     "when the customer says the invoice is missing or wrong. Do not use to "
                     "change the billing address; that needs a human."),
     "params": {"order_id": {"type": "string", "description": "The order id, digits only"}},
     "returns": "sent: true, the masked email it went to",
     "errors": ["no_invoice: order was never invoiced", "throttled: already sent twice today"]},
    {"name": "escalate_to_human",
     "description": ("Hand the conversation to a support agent. Use when the customer asks for "
                     "a person, or after two failed attempts on the same request. Do not use "
                     "for questions you can answer with the other tools."),
     "params": {"summary": {"type": "string", "description": "One or two sentences for the agent"},
                "urgency": {"type": "string", "description": "normal or urgent"}},
     "returns": "ticket id, queue position",
     "errors": ["queue_closed: outside 9am to 9pm IST"]},
]

REQUESTS = [
    ("where is my order 4471", "find_order"),
    ("did order 4471 ship yet", "find_order"),
    ("refund order 4471, the mug arrived cracked", "refund_order"),
    ("i want my money back for order 2210", "refund_order"),
    ("do you have the blue kettle in stock", "check_stock"),
    ("how many mugs are left", "check_stock"),
    ("please resend my invoice for order 8890", "send_invoice"),
    ("i never got the gst invoice", "send_invoice"),
    ("connect me to a person", "escalate_to_human"),
    ("this is the third time i have asked, get me a human", "escalate_to_human"),
]


def words(text):
    return [w for w in re.findall(r"[a-z0-9_]+", text.lower()) if w not in STOPWORDS]


def lint_tool(tool):
    """Return the findings for one tool definition. Codes are stable so you can gate CI on them."""
    findings = []
    name = tool.get("name", "")
    description = (tool.get("description") or "").strip()
    params = tool.get("params") or {}

    head = name.split("_")[0]
    if head in VAGUE_NAMES or "_" not in name:
        findings.append(("VAGUE_NAME", "%s: the name says nothing about the action" % name))
    if len(description) < 40:
        findings.append(("THIN_DESCRIPTION", "%s: description is %d characters" % (name, len(description))))
    lowered = description.lower()
    if "use when" not in lowered:
        findings.append(("NO_TRIGGER", "%s: does not say when to use it" % name))
    if "do not use" not in lowered and "not for" not in lowered:
        findings.append(("NO_BOUNDARY", "%s: does not say when to use something else" % name))
    if not params:
        findings.append(("NO_PARAMS", "%s: no parameters documented" % name))
    for param, spec in params.items():
        text = (spec.get("description") or "").strip().lower()
        if text in GENERIC_PARAMS:
            findings.append(("GENERIC_PARAM", "%s.%s: parameter description says nothing" % (name, param)))
        if spec.get("type") in ("object", "any") and not spec.get("properties"):
            findings.append(("UNBOUNDED_OBJECT", "%s.%s: free-form object, the model has to invent it" % (name, param)))
        if spec.get("type") == "boolean" and param not in ("dry_run", "confirmed"):
            findings.append(("BOOLEAN_TRAP", "%s.%s: a flag the model has to guess" % (name, param)))
    if not tool.get("returns"):
        findings.append(("NO_RESULT_SHAPE", "%s: does not say what comes back" % name))
    if not tool.get("errors"):
        findings.append(("NO_ERRORS", "%s: does not say how it fails" % name))
    return findings


def lint_catalog(tools):
    return {tool["name"]: lint_tool(tool) for tool in tools}


def tool_tokens(tool):
    """What the model can see: name, description, parameter names and their descriptions."""
    tokens = set()
    for part in tool["name"].split("_"):
        tokens.add(part)
    tokens.update(words(tool.get("description", "")))
    for param, spec in (tool.get("params") or {}).items():
        tokens.update(words(param))
        tokens.update(words(spec.get("description", "")))
    return tokens


def select(request, tools, threshold=2):
    """A scripted stand-in for the model: score each tool by overlap, abstain when nothing fits."""
    wanted = words(request)
    best, best_score = None, 0
    for tool in tools:
        tokens = tool_tokens(tool)
        score = sum(2 if w in tool["name"] else 1 for w in wanted if w in tokens)
        if score > best_score:
            best, best_score = tool, score
    if best_score < threshold:
        return None, best_score
    return best["name"], best_score


def evaluate(tools, requests=REQUESTS, threshold=2):
    rows, correct, abstained, wrong = [], 0, 0, 0
    for request, expected in requests:
        picked, score = select(request, tools, threshold)
        if picked is None:
            abstained += 1
        elif picked == expected:
            correct += 1
        else:
            wrong += 1
        rows.append({"request": request, "expected": expected, "picked": picked, "score": score})
    return {"rows": rows, "accuracy": correct / len(requests), "correct": correct,
            "abstained": abstained, "wrong": wrong}


def main():
    print("Tool design: what the model can actually see\n")

    print("1. Lint the vague catalog")
    vague = lint_catalog(VAGUE_CATALOG)
    for name, findings in vague.items():
        codes = ", ".join(code for code, _ in findings)
        print("   %-14s %2d findings: %s" % (name, len(findings), codes))
    print("   total: %d findings across %d tools\n" % (sum(len(f) for f in vague.values()), len(vague)))

    print("2. Lint the careful catalog")
    good = lint_catalog(GOOD_CATALOG)
    for name, findings in good.items():
        print("   %-18s %d findings" % (name, len(findings)))
    print("   total: %d findings across %d tools\n" % (sum(len(f) for f in good.values()), len(good)))

    print("3. Selection accuracy, same ten requests, two catalogs")
    bad = evaluate(VAGUE_CATALOG)
    fine = evaluate(GOOD_CATALOG)
    print("   %-6s %-10s %-14s %-14s" % ("", "accuracy", "abstained", "wrong tool"))
    print("   %-6s %-10s %-14s %-14s" % ("vague", "%.0f%%" % (bad["accuracy"] * 100),
                                          bad["abstained"], bad["wrong"]))
    print("   %-6s %-10s %-14s %-14s" % ("careful", "%.0f%%" % (fine["accuracy"] * 100),
                                          fine["abstained"], fine["wrong"]))
    print()

    print("4. Where the vague catalog goes wrong")
    for row in bad["rows"]:
        if row["picked"] != row["expected"]:
            print("   %-46s wanted %-16s got %s" % (row["request"][:46], row["expected"],
                                                     row["picked"] or "no tool"))
    print()

    print("5. Where the careful catalog still loses")
    missed = [row for row in fine["rows"] if row["picked"] != row["expected"]]
    if not missed:
        print("   nothing missed on these ten; ten is not a benchmark, it is a smoke test")
    for row in missed:
        print("   %-46s wanted %-16s got %s" % (row["request"][:46], row["expected"],
                                                 row["picked"] or "no tool"))
    print()
    print("A selection score is not the whole story: a tool can be picked correctly and then")
    print("called with wrong arguments. Score arguments next, with the same fixture file.")


if __name__ == "__main__":
    main()
