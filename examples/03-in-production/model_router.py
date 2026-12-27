"""Send each request to the cheapest model that can take it, and escalate when unsure.

Runs offline, no dependencies:

    python model_router.py

Two rules decide the route, in this order. Capability first: a model that
cannot call tools does not get a tool-using task, whatever its confidence.
Then price: among the models that can, try the cheapest and move up only when
the answer comes back unsure or the call fails. Every escalation is a cost, so
the last part of this file measures the routing instead of assuming it helped.
"""

# Illustrative prices, US dollars per million tokens. Substitute the real ones
# for the models you use: the arithmetic is the point, not these numbers.
PRICES = {
    "small": (0.15, 0.60),
    "mid": (1.00, 4.00),
    "frontier": (4.00, 20.00),
}

CAPABILITIES = {
    "small": {"classify", "extract"},
    "mid": {"classify", "extract", "summarise", "tool_use"},
    "frontier": {"classify", "extract", "summarise", "tool_use", "reason"},
}

ORDER = ["small", "mid", "frontier"]


def route(capability, order=ORDER):
    """The chain to try, cheapest first, restricted to models that can do the job."""
    chain = [m for m in order if capability in CAPABILITIES[m]]
    if not chain:
        raise ValueError("no model in the lineup has %r" % capability)
    return chain


def cost(attempts, tokens_in, tokens_out, prices=PRICES):
    """What the attempts actually cost, retries and escalations included."""
    total = 0.0
    for attempt in attempts:
        if attempt["status"] != "ok":
            continue
        price_in, price_out = prices[attempt["model"]]
        total += tokens_in / 1e6 * price_in + tokens_out / 1e6 * price_out
    return round(total, 6)


def run(request, call, threshold=0.6, order=ORDER):
    """Try the chain in order. Stop at the first answer confident enough."""
    chain = route(request["capability"], order)
    attempts = []
    best = None
    for model in chain:
        try:
            out = call(model, request)
        except Exception as exc:
            attempts.append({"model": model, "status": "error", "error": type(exc).__name__})
            continue
        attempts.append({"model": model, "status": "ok", "confidence": out["confidence"]})
        if best is None or out["confidence"] > best["confidence"]:
            best = dict(out, model=model)
        if out["confidence"] >= threshold:
            return {
                "status": "ok",
                "answer": out["answer"],
                "model": model,
                "confidence": out["confidence"],
                "attempts": attempts,
                "escalated": len(attempts) > 1,
            }
    if best is None:
        return {"status": "failed", "answer": None, "model": None, "confidence": 0.0,
                "attempts": attempts, "escalated": True}
    # Nothing cleared the bar. Keep the best answer, but say so.
    return {
        "status": "low_confidence",
        "answer": best["answer"],
        "model": best["model"],
        "confidence": best["confidence"],
        "attempts": attempts,
        "escalated": len(attempts) > 1,
    }


def baseline(requests, call, order=ORDER):
    """What the same traffic costs if every request goes to the most expensive model."""
    total = 0.0
    for request in requests:
        out = call("frontier", request)
        total += cost([{"model": "frontier", "status": "ok", "confidence": out["confidence"]}],
                      request["tokens_in"], request["tokens_out"])
    return round(total, 6)


def measure(requests, call, thresholds=(0.3, 0.6, 0.9)):
    """Cost and wrong answers at each threshold, against always-frontier."""
    rows = []
    for threshold in thresholds:
        spent = 0.0
        wrong = 0
        for request in requests:
            result = run(request, call, threshold=threshold)
            spent += cost(result["attempts"], request["tokens_in"], request["tokens_out"])
            if result["answer"] != request["expected"]:
                wrong += 1
        rows.append({"threshold": threshold, "cost": round(spent, 6), "wrong": wrong})
    return {"rows": rows, "baseline": baseline(requests, call)}


# -- a scripted stand-in for the models -------------------------------------

REQUESTS = [
    {"id": "r1", "capability": "classify", "text": "password reset request",
     "expected": "account", "tokens_in": 900, "tokens_out": 40},
    {"id": "r2", "capability": "extract", "text": "invoice with a smudged date",
     "expected": "partial", "tokens_in": 2200, "tokens_out": 180},
    {"id": "r3", "capability": "reason", "text": "why did refunds spike in March",
     "expected": "analysis", "tokens_in": 4000, "tokens_out": 900},
    {"id": "r4", "capability": "summarise", "text": "long thread, small model times out",
     "expected": "summary", "tokens_in": 6000, "tokens_out": 300},
    {"id": "r5", "capability": "summarise", "text": "two documents that disagree",
     "expected": "summary", "tokens_in": 5000, "tokens_out": 300},
    {"id": "r6", "capability": "classify", "text": "ambiguous complaint",
     "expected": "billing", "tokens_in": 800, "tokens_out": 40},
]

SCRIPT = {
    ("small", "r1"): {"confidence": 0.93, "answer": "account"},
    ("small", "r2"): {"confidence": 0.55, "answer": "partial"},
    ("mid", "r2"): {"confidence": 0.88, "answer": "partial"},
    ("frontier", "r3"): {"confidence": 0.91, "answer": "analysis"},
    ("mid", "r4"): TimeoutError("mid model timed out"),
    ("frontier", "r4"): {"confidence": 0.90, "answer": "summary"},
    ("small", "r5"): {"confidence": 0.45, "answer": "summary-a"},
    ("mid", "r5"): {"confidence": 0.52, "answer": "summary-a"},
    ("frontier", "r5"): {"confidence": 0.86, "answer": "summary"},
    # confident and wrong: no threshold catches this one
    ("small", "r6"): {"confidence": 0.90, "answer": "shipping"},
    ("frontier", "r6"): {"confidence": 0.88, "answer": "billing"},
}


def scripted(model, request):
    out = SCRIPT.get((model, request["id"]))
    if out is None:
        if model == "frontier":
            # the top tier is the baseline: it gets everything right
            return {"confidence": 0.95, "answer": request["expected"]}
        raise LookupError("no scripted reply for %s/%s" % (model, request["id"]))
    if isinstance(out, Exception):
        raise out
    return out


def demo():
    print("Chains, decided by capability and then price")
    for capability in ("classify", "summarise", "reason"):
        print("  %-10s %s" % (capability, route(capability)))
    print()

    print("Six requests, threshold 0.6")
    spent = 0.0
    for request in REQUESTS:
        result = run(request, scripted)
        spent += cost(result["attempts"], request["tokens_in"], request["tokens_out"])
        path = " -> ".join("%s(%s)" % (a["model"], a["status"]) for a in result["attempts"])
        print("  %s %-9s %-11s answer=%-11s %s" % (
            request["id"], request["capability"], path, result["answer"], result["status"]))
    print("  spent: $%.4f" % spent)
    print("  always frontier: $%.4f" % baseline(REQUESTS, scripted))
    print()

    print("Same traffic at three thresholds")
    measured = measure(REQUESTS, scripted)
    for row in measured["rows"]:
        print("  threshold %.1f  cost $%.4f  wrong answers %d of %d" % (
            row["threshold"], row["cost"], row["wrong"], len(REQUESTS)))
    print("  always frontier cost $%.4f" % measured["baseline"])
    print()
    print("The cheap threshold wins on cost and loses on correctness. The expensive")
    print("one escalates everything and costs more than sending it all to the top.")
    print("A confidence score cannot catch a confident wrong answer, which is why")
    print("chapter 25's evals run per tier and not just on the final answer.")


if __name__ == "__main__":
    demo()
