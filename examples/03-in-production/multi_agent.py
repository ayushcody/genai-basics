"""A supervisor with workers: split the work, fan out, merge, verify.

Runs offline, no dependencies:

    python multi_agent.py

One agent reading three documents in one context window is cheap and, for a
question about a single fact, correct. Splitting the reading across workers
costs more tokens and buys two things: each worker gets a whole context window
of its own, and the lead sees every finding with its source instead of a
summary it cannot check. The last section puts a number on the cost.
"""

DOCS = {
    "A": "Returns policy. Refunds are accepted within 30 days of delivery. "
         "Items must be unused. Refunds go back to the original payment method.",
    "B": "Supplier terms. Refunds are accepted within 14 days of delivery. "
         "A restocking fee of 10 percent applies.",
    "C": "Customer help page. Refunds within 30 days of delivery. After 30 days, "
         "store credit only.",
}

TASK = "What is the refund window, and do the documents agree?"


def plan(task, doc_ids):
    """The lead decides what to ask each worker. One question, one document."""
    return [{"doc": doc_id, "question": "What does this document say about the refund window?"}
            for doc_id in doc_ids]


def worker(subtask, docs=DOCS, fail=()):
    """Read one document and return claims with the sentence they came from."""
    doc_id = subtask["doc"]
    if doc_id in fail:
        raise TimeoutError("worker for %s timed out" % doc_id)
    text = docs[doc_id]
    claims = []
    for sentence in text.split(". "):
        if "refund" not in sentence.lower():
            continue
        days = None
        for word in sentence.replace(".", " ").split():
            if word.isdigit():
                days = word
                break
        if days:
            claims.append({
                "field": "refund_window",
                "value": "%s days" % days,
                "quote": sentence.strip().rstrip("."),
                "source": doc_id,
            })
    return {"doc": doc_id, "claims": claims, "tokens": 900}


def merge(results):
    """One list of claims, duplicates removed, every claim keeping its source."""
    seen = set()
    claims = []
    for result in results:
        if not result:
            continue
        for claim in result["claims"]:
            key = (claim["field"], claim["value"], claim["source"])
            if key in seen:
                continue
            seen.add(key)
            claims.append(claim)
    return claims


def conflicts(claims):
    """Same field, different values. Keep both sides: the disagreement is the finding."""
    by_field = {}
    for claim in claims:
        by_field.setdefault(claim["field"], {}).setdefault(claim["value"], []).append(claim["source"])
    out = []
    for field, values in by_field.items():
        if len(values) > 1:
            out.append({
                "field": field,
                "values": [{"value": value, "sources": sorted(sources)}
                           for value, sources in sorted(values.items())],
            })
    return out


def answer(claims, gaps=()):
    """Report what the sources say, and say where they disagree instead of picking."""
    conflict_list = conflicts(claims)
    if conflict_list:
        parts = []
        for conflict in conflict_list:
            pieces = ["%s (%s)" % (v["value"], ", ".join(v["sources"])) for v in conflict["values"]]
            parts.append("%s: %s" % (conflict["field"], "; ".join(pieces)))
        text = "The documents disagree. " + " | ".join(parts)
    elif claims:
        first = claims[0]
        sources = sorted({c["source"] for c in claims})
        text = "%s: %s (%s)" % (first["field"], first["value"], ", ".join(sources))
    else:
        text = "No document answers the question."
    if gaps:
        text += " Missing: %s." % ", ".join(sorted(gaps))
    return {"text": text, "conflicts": conflict_list, "gaps": sorted(gaps)}


def supervise(task, doc_ids, budget=5, fail=()):
    """Plan, fan out, merge, verify. The budget caps the number of worker calls."""
    subtasks = plan(task, doc_ids)
    results, gaps, calls, tokens = [], [], 0, 600  # 600 for the lead's plan
    for subtask in subtasks:
        if calls >= budget:
            gaps.append(subtask["doc"])
            continue
        calls += 1
        try:
            result = worker(subtask, fail=fail)
        except TimeoutError:
            gaps.append(subtask["doc"])
            continue
        results.append(result)
        tokens += result["tokens"]
    claims = merge(results)
    tokens += 400  # the verifier reads every claim with its quote
    return {
        "answer": answer(claims, gaps),
        "claims": claims,
        "calls": calls,
        "tokens": tokens,
        "workers": len(subtasks),
    }


def single_agent(task, docs=DOCS):
    """The baseline: one context window, one call, no cross-checking."""
    text = " ".join(docs.values())
    tokens = 2400 + 300
    if "30 days" in text:
        window = "30 days"
    else:
        window = "14 days"
    return {
        "answer": {"text": "refund_window: %s" % window, "conflicts": [], "gaps": []},
        "calls": 1,
        "tokens": tokens,
    }


def demo():
    print("Supervisor, budget of 5 worker calls")
    out = supervise(TASK, ["A", "B", "C"])
    print("  answer:", out["answer"]["text"])
    for conflict in out["answer"]["conflicts"]:
        for value in conflict["values"]:
            print("    %-8s %-12s %s" % (conflict["field"], value["value"], ", ".join(value["sources"])))
    print("  calls: %d  tokens: %d" % (out["calls"], out["tokens"]))
    print()

    print("Single agent, same question")
    one = single_agent(TASK)
    print("  answer:", one["answer"]["text"])
    print("  calls: %d  tokens: %d" % (one["calls"], one["tokens"]))
    print("  the conflict is gone: one context window, one voice, no second reader")
    print()

    print("A worker that times out")
    out = supervise(TASK, ["A", "B", "C"], fail=("B",))
    print("  answer:", out["answer"]["text"])
    print("  gaps:", out["answer"]["gaps"])
    print()

    print("A budget too small to finish")
    out = supervise(TASK, ["A", "B", "C"], budget=2)
    print("  answer:", out["answer"]["text"])
    print("  gaps:", out["answer"]["gaps"], " calls:", out["calls"])


if __name__ == "__main__":
    demo()
