"""Online evaluation: a calibrated judge, a rate you can believe, and drift.

Runs offline, no dependencies:

    python online_eval.py

Offline evals answer "did I break it". These answer "is it still working on
today's traffic": a sampled judge whose threshold was set against human labels,
a refusal rate with a confidence interval so a quiet week does not page anyone,
and a drift number that says the input distribution moved.
"""

import math
import random
from collections import Counter

SCORE_EDGES = (0.5, 1.5, 2.5, 3.5)   # bins for judge scores 0..4


def wilson_lower(successes, n, z=1.96):
    """Lower bound of a proportion. 6 of 400 is not the same claim as 42 of 400."""
    if n == 0:
        return 0.0
    p = successes / n
    denominator = 1 + z * z / n
    centre = p + z * z / (2 * n)
    spread = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (centre - spread) / denominator)


def calibrate(judge_scores, human_bad, thresholds=(1, 2, 3, 4)):
    """Pick the judge threshold against human labels, and report what it buys."""
    results = []
    for threshold in thresholds:
        predicted = [score >= threshold for score in judge_scores]
        tp = sum(1 for p, h in zip(predicted, human_bad) if p and h)
        fp = sum(1 for p, h in zip(predicted, human_bad) if p and not h)
        fn = sum(1 for p, h in zip(predicted, human_bad) if not p and h)
        tn = sum(1 for p, h in zip(predicted, human_bad) if not p and not h)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        results.append({"threshold": threshold, "precision": precision, "recall": recall,
                        "f1": f1, "agreement": (tp + tn) / len(judge_scores)})
    best = max(results, key=lambda r: (r["f1"], r["agreement"]))
    return {"sweep": results, "best": best}


def bin_index(score):
    return sum(1 for edge in SCORE_EDGES if score >= edge)


def proportions(scores):
    counts = Counter(bin_index(s) for s in scores)
    n = len(scores)
    return {i: counts.get(i, 0) / n for i in range(len(SCORE_EDGES) + 1)}


def psi(baseline_scores, current_scores):
    """Population stability index over judge-score bins. 0 means the shape is unchanged."""
    base, current = proportions(baseline_scores), proportions(current_scores)
    total = 0.0
    for i in base:
        b = base[i] or 1e-4
        c = current[i] or 1e-4
        total += (c - b) * math.log(c / b)
    return total


def drift_reading(value):
    """Rule of thumb from scorecard practice, not a law: under 0.1 stable, 0.1 to 0.25 watch."""
    if value < 0.10:
        return "stable"
    if value < 0.25:
        return "watch"
    return "shifted"


def decide(signals, baseline_refusal=0.008, refusal_floor=0.02):
    """Page on user-visible failure, ticket on drift, stay quiet otherwise."""
    actions = []
    if signals.get("hard_error_rate", 0) > 0.01:
        actions.append("page: %.1f%% of requests failed" % (100 * signals["hard_error_rate"]))
    refusals = signals.get("refusals", 0)
    requests = signals.get("requests", 1)
    rate = refusals / requests
    lower = wilson_lower(refusals, requests)
    if rate > refusal_floor and lower > baseline_refusal:
        actions.append("page: refusal rate %.1f%% (lower bound %.1f%%) above the %.1f%% baseline"
                       % (100 * rate, 100 * lower, 100 * baseline_refusal))
    drift = signals.get("drift")
    if drift is not None and drift_reading(drift) != "stable":
        actions.append("ticket: judge-score drift %.2f (%s)" % (drift, drift_reading(drift)))
    return actions or ["ok: nothing worth waking anyone for"]


def make_labels(seed=7, n=60, bad_rate=0.35):
    rng = random.Random(seed)
    bad_weights = (0.05, 0.15, 0.25, 0.30, 0.25)
    good_weights = (0.30, 0.35, 0.25, 0.07, 0.03)
    scores, labels = [], []
    for _ in range(n):
        bad = rng.random() < bad_rate
        weights = bad_weights if bad else good_weights
        scores.append(rng.choices([0, 1, 2, 3, 4], weights=weights, k=1)[0])
        labels.append(bad)
    return scores, labels


if __name__ == "__main__":
    scores, labels = make_labels()
    cal = calibrate(scores, labels)
    print("judge calibration on %d human-labelled samples (%d marked bad by the human)"
          % (len(labels), sum(labels)))
    for row in cal["sweep"]:
        print("  threshold %d: precision %.2f  recall %.2f  f1 %.2f  agreement %.2f"
              % (row["threshold"], row["precision"], row["recall"], row["f1"], row["agreement"]))
    print("chosen: score >= %d (f1 %.2f, agreement %.2f)"
          % (cal["best"]["threshold"], cal["best"]["f1"], cal["best"]["agreement"]))

    print("\nrefusal rate, same week, two sample sizes:")
    for refusals, requests in ((6, 400), (42, 400)):
        print("  %d of %d = %.1f%%, lower bound %.1f%%" % (refusals, requests,
              100 * refusals / requests, 100 * wilson_lower(refusals, requests)))
    print("  decision, 6 of 400:", decide({"refusals": 6, "requests": 400}))
    print("  decision, 42 of 400:", decide({"refusals": 42, "requests": 400}))

    rng = random.Random(11)
    baseline = [rng.choices([0, 1, 2, 3, 4], weights=(0.30, 0.35, 0.25, 0.07, 0.03), k=1)[0]
                for _ in range(500)]
    shifted = [rng.choices([0, 1, 2, 3, 4], weights=(0.22, 0.30, 0.28, 0.13, 0.07), k=1)[0]
               for _ in range(500)]
    small = [rng.choices([0, 1, 2, 3, 4], weights=(0.29, 0.35, 0.25, 0.08, 0.03), k=1)[0]
             for _ in range(500)]
    heavy = [rng.choices([0, 1, 2, 3, 4], weights=(0.10, 0.20, 0.30, 0.25, 0.15), k=1)[0]
             for _ in range(500)]
    print("\ndrift against the baseline week:")
    for name, current in (("quiet week", small), ("quality drop", shifted), ("after a model swap", heavy)):
        value = psi(baseline, current)
        print("  %s: psi %.3f (%s)" % (name, value, drift_reading(value)))
        print("   ", decide({"drift": value}))
