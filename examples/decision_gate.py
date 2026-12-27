"""Decision models: a probability, a threshold set from cost, and an abstain band.

Runs offline, standard library only:

    python decision_gate.py

A decision model returns P(yes) instead of a paragraph. That is only useful if
the number is calibrated and the cut is chosen from what each kind of mistake
costs. This scores a small labelled set, builds a reliability table, sets the
threshold from the cost asymmetry, and routes the uncertain middle to abstain.
"""

LABELLED = [
    ("i want a refund for order 4412", 1),
    ("where is my refund", 1),
    ("money back please, the kettle arrived broken", 1),
    ("refund status on the return i sent", 1),
    ("can you cancel and refund the whole order", 1),
    ("the refund never arrived", 1),
    ("i was charged twice, please refund one", 1),
    ("refund", 1),
    ("return this and give me my money back", 1),
    ("how long does a refund take", 1),
    ("please process the refund today", 1),
    ("i sent the kettle back last week and heard nothing", 1),
    ("the item was faulty, i want my money back", 1),
    ("can i get a refund on a sale item", 1),
    ("where is my order", 0),
    ("how long does delivery take", 0),
    ("can i change my delivery address", 0),
    ("when will the blue kettle be back in stock", 0),
    ("do you ship to pune", 0),
    ("what payment methods do you accept", 0),
    ("my order arrived, thank you", 0),
    ("how do i track my parcel", 0),
    ("is the blue kettle available", 0),
    ("can i pay cash on delivery", 0),
    ("what is the warranty on the kettle", 0),
    ("the refund team was rude on the phone", 0),
    ("how do i print the return label", 0),
    ("does the refund policy cover sale items", 0),
]

REFUND_WORDS = ("refund", "money back")
STRONG = ("charged twice", "process the refund", "cancel and refund")


def score(text):
    """Stand-in for a decision model: P(this is a refund request).

    Deterministic, and deliberately not perfect. Two of the non-refund cases
    mention the refund team and the refund policy, which is exactly the kind of
    near miss a real decision model makes.
    """
    t = text.lower()
    p = 0.07
    if any(w in t for w in REFUND_WORDS):
        p = 0.78
    if any(w in t for w in STRONG):
        p = 0.92
    if t.strip() == "refund":
        p = 0.97
    if "how long does a refund take" in t:
        p = 0.68
    if "refund policy" in t or "refund team" in t:
        p = 0.55
    if "back in stock" in t:
        p = 0.20
    if not any(w in t for w in REFUND_WORDS) and "back in stock" not in t:
        p = min(p, 0.15)
    p = round(min(0.99, max(0.01, p + ((len(t) % 5) - 2) * 0.01)), 3)
    return p


def bayes_threshold(cost_false_positive, cost_false_negative):
    """The cut where the expected cost of yes equals the expected cost of no."""
    return cost_false_positive / (cost_false_positive + cost_false_negative)


def gate(p, threshold, band=0.0):
    """yes, no, or abstain.

    `band` is the region around 0.5 where the score itself is uninformative:
    a model that says 0.5 does not know, whatever your cut is. It is not a
    region around the threshold, because a cut near 0.1 would otherwise abstain
    on every clearly negative case.
    """
    if band and (0.5 - band) <= p <= (0.5 + band):
        return "abstain"
    return "yes" if p > threshold else "no"


def reliability(cases, bins=5):
    """Predicted against observed, per score bin."""
    rows = []
    for i in range(bins):
        lo, hi = i / bins, (i + 1) / bins
        bucket = [(p, y) for p, y in cases if lo <= p < hi or (i == bins - 1 and p == 1.0)]
        if not bucket:
            continue
        mean_p = sum(p for p, _ in bucket) / len(bucket)
        observed = sum(y for _, y in bucket) / len(bucket)
        rows.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": len(bucket),
                     "mean_score": round(mean_p, 3), "observed": round(observed, 3),
                     "gap": round(mean_p - observed, 3)})
    return rows


def expected_cost(cases, threshold, band, cost_fp=1.0, cost_fn=9.0, cost_abstain=0.2):
    """Cost of the gate on a labelled set, counting abstains as escalations."""
    total, abstains, fp, fn = 0.0, 0, 0, 0
    for p, y in cases:
        decision = gate(p, threshold, band)
        if decision == "abstain":
            abstains += 1
            total += cost_abstain
            continue
        said_yes = decision == "yes"
        if said_yes and y == 0:
            fp += 1
            total += cost_fp
        elif not said_yes and y == 1:
            fn += 1
            total += cost_fn
    return {"threshold": threshold, "band": band, "cost": round(total, 2),
            "abstains": abstains, "false_positive": fp, "false_negative": fn}


def main():
    cases = [(score(text), label) for text, label in LABELLED]
    positives = sum(label for _, label in LABELLED)
    print(f"{len(cases)} labelled cases, {positives} refunds\n")

    print("reliability of the decision model on this sample")
    for row in reliability(cases):
        print(f"  {row['bin']:<8} n={row['n']:<3} score={row['mean_score']:<6} "
              f"observed={row['observed']:<6} gap={row['gap']:+.3f}")

    cut = bayes_threshold(cost_false_positive=1.0, cost_false_negative=9.0)
    print(f"\nthreshold from a 1:9 cost ratio: {cut:.3f}")

    print("\nwhat each cut costs on this sample")
    for threshold, band in [(0.5, 0.0), (0.5, 0.15), (cut, 0.0), (cut, 0.15)]:
        c = expected_cost(cases, threshold, band)
        print(f"  cut={threshold:.3f} band={band:.2f} cost={c['cost']:<6} "
              f"abstain={c['abstains']:<2} fp={c['false_positive']} fn={c['false_negative']}")

    print("\nwhat the gate says case by case, at a balanced cut with a 0.15 band")
    for text, label in LABELLED:
        p = score(text)
        print(f"  {p:.2f} {gate(p, 0.5, 0.15):<8} label={label}  {text}")


if __name__ == "__main__":
    main()
