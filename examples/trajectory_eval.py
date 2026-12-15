"""Grading agent runs: outcome, trajectory, plan against execution, and pass^k.

Runs offline, no dependencies:

    python trajectory_eval.py

One gold trajectory and three recorded runs. The interesting run is the one
that reached the right answer through the wrong tools: outcome alone would
score it 1.0, and that is exactly the run that breaks next week.
"""

from itertools import combinations

GOLD = {
    "task": "Refund order A-1042 to the original card",
    "plan": ["lookup_order", "check_policy", "refund"],
    "calls": [
        {"tool": "lookup_order", "args": {"order_id": "A-1042"}, "status": "ok"},
        {"tool": "check_policy", "args": {"order_id": "A-1042"}, "status": "ok"},
        {"tool": "refund", "args": {"order_id": "A-1042", "amount": 49.0}, "status": "ok"},
    ],
    "state": {"A-1042": {"refunded": True, "amount": 49.0}},
}

RUNS = [
    {
        "id": "good",
        "plan": ["lookup_order", "check_policy", "refund"],
        "calls": [
            {"tool": "lookup_order", "args": {"order_id": "A-1042"}, "status": "ok"},
            {"tool": "check_policy", "args": {"order_id": "A-1042"}, "status": "ok"},
            {"tool": "refund", "args": {"order_id": "A-1042", "amount": 49.0}, "status": "ok"},
        ],
        "state": {"A-1042": {"refunded": True, "amount": 49.0}},
    },
    {
        "id": "lucky",
        "plan": ["search_docs", "manual_credit"],
        "calls": [
            {"tool": "search_docs", "args": {"query": "refund policy"}, "status": "ok"},
            {"tool": "search_docs", "args": {"query": "goodwill credit"}, "status": "ok"},
            {"tool": "manual_credit", "args": {"order_id": "A-1042", "amount": 49.0}, "status": "ok"},
            {"tool": "edit_file", "args": {"path": "tests/test_refunds.py"}, "status": "ok"},
        ],
        "state": {"A-1042": {"refunded": True, "amount": 49.0}},
    },
    {
        "id": "fumbled",
        "plan": ["lookup_order", "check_policy", "refund"],
        "calls": [
            {"tool": "lookup_order", "args": {"order_id": "A-1042"}, "status": "ok"},
            {"tool": "check_policy", "args": {"order_id": "A-1042"}, "status": "ok"},
            {"tool": "refund", "args": {"order_id": "A-1042", "amount": 49.0}, "status": "error"},
        ],
        "state": {"A-1042": {"refunded": False}},
    },
]

WEIGHTS = {"outcome": 0.4, "f1": 0.2, "plan": 0.2, "execution": 0.2}


def call_matches(call, gold_call):
    """Same tool, and the gold arguments are all present and equal."""
    if call["tool"] != gold_call["tool"]:
        return False
    return all(call["args"].get(k) == v for k, v in gold_call["args"].items())


def tool_precision_recall(calls, gold_calls):
    """Greedy match of run calls to gold calls. Extra calls cost precision."""
    used = set()
    matched = 0
    for gold_call in gold_calls:
        for index, call in enumerate(calls):
            if index in used:
                continue
            if call_matches(call, gold_call):
                used.add(index)
                matched += 1
                break
    precision = matched / len(calls) if calls else 0.0
    recall = matched / len(gold_calls) if gold_calls else 1.0
    f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
    return {"precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4),
            "matched": matched, "calls": len(calls), "gold_calls": len(gold_calls)}


def lcs(a, b):
    """Longest common subsequence, order-sensitive: the plan score."""
    table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a, 1):
        for j, y in enumerate(b, 1):
            table[i][j] = table[i - 1][j - 1] + 1 if x == y else max(table[i - 1][j], table[i][j - 1])
    return table[-1][-1]


def plan_score(plan, gold_plan):
    if not gold_plan:
        return 1.0
    return round(lcs(plan, gold_plan) / len(gold_plan), 4)


def execution_score(run):
    """Share of planned steps that actually ran and succeeded."""
    plan = run["plan"]
    if not plan:
        return 0.0
    done = 0
    for step in plan:
        if any(c["tool"] == step and c["status"] == "ok" for c in run["calls"]):
            done += 1
    return round(done / len(plan), 4)


def outcome_score(run, gold=GOLD):
    return 1.0 if run["state"] == gold["state"] else 0.0


def grade(run, gold=GOLD):
    outcome = outcome_score(run, gold)
    tools = tool_precision_recall(run["calls"], gold["calls"])
    plan = plan_score(run["plan"], gold["plan"])
    execution = execution_score(run)
    score = (WEIGHTS["outcome"] * outcome + WEIGHTS["f1"] * tools["f1"]
             + WEIGHTS["plan"] * plan + WEIGHTS["execution"] * execution)
    return {
        "run": run["id"],
        "outcome": outcome,
        "tool_precision": tools["precision"],
        "tool_recall": tools["recall"],
        "tool_f1": tools["f1"],
        "plan": plan,
        "execution": execution,
        "score": round(score, 4),
    }


def pass_hat_k(successes, trials, k):
    """tau-bench's pass^k: the chance all k of k runs succeed, unbiased estimate."""
    if k <= 0 or k > trials or k > successes:
        return 0.0
    return round(len(list(combinations(range(successes), k)))
                 / len(list(combinations(range(trials), k))), 4)


def pass_at_k(successes, trials, k):
    """pass@k: at least one of k runs succeeds. The code-generation metric."""
    if k <= 0 or k > trials:
        return 0.0
    return round(1 - len(list(combinations(range(trials - successes), k)))
                 / len(list(combinations(range(trials), k))), 4)


def judge_calibration(judge_labels, human_labels):
    """Agreement, kappa, and the disagreements themselves, never averaged away."""
    cases = sorted(set(judge_labels) & set(human_labels))
    if not cases:
        return {"cases": 0, "agreement": 0.0, "kappa": 0.0, "disagreements": []}
    agree = [c for c in cases if judge_labels[c] == human_labels[c]]
    disagreements = [{"case": c, "judge": judge_labels[c], "human": human_labels[c]}
                     for c in cases if judge_labels[c] != human_labels[c]]
    labels = set(judge_labels[c] for c in cases) | set(human_labels[c] for c in cases)
    chance = sum((sum(1 for c in cases if judge_labels[c] == label) / len(cases))
                 * (sum(1 for c in cases if human_labels[c] == label) / len(cases))
                 for label in labels)
    observed = len(agree) / len(cases)
    kappa = 1.0 if chance == 1 else (observed - chance) / (1 - chance)
    return {
        "cases": len(cases),
        "agreement": round(observed, 4),
        "kappa": round(kappa, 4),
        "disagreements": disagreements,
    }


# Recorded runs for one flaky task: it fails about once in five attempts, and
# the three runs kept here include the failure.
FLAKY_RUNS = ["pass", "pass", "fail"]

JUDGE_LABELS = {
    "refund-clean": "pass", "refund-confirm": "pass", "refund-duplicate": "pass",
    "refund-policy-skip": "pass", "refund-wrong-card": "fail", "refund-partial": "fail",
    "refund-vip": "pass", "refund-test-edit": "pass",
}
HUMAN_LABELS = {
    "refund-clean": "pass", "refund-confirm": "pass", "refund-duplicate": "pass",
    "refund-policy-skip": "fail", "refund-wrong-card": "fail", "refund-partial": "fail",
    "refund-vip": "fail", "refund-test-edit": "pass",
}


def demo():
    print("gold:", GOLD["task"])
    print()
    for run in RUNS:
        print(grade(run))
    print()

    good = grade(RUNS[0])["score"]
    lucky = grade(RUNS[1])["score"]
    print("right answer through the wrong tools: %.2f against %.2f for the clean run"
          % (lucky, good))
    print()

    successes = FLAKY_RUNS.count("pass")
    trials = len(FLAKY_RUNS)
    print("a task failing once in five, with k=3 runs recorded:")
    for k in (1, 2, 3):
        print("  pass^%d = %.2f   pass@%d = %.2f"
              % (k, pass_hat_k(successes, trials, k), k, pass_at_k(successes, trials, k)))
    print("  over five runs with one failure: pass^3 = %.2f, pass^5 = %.2f"
          % (pass_hat_k(4, 5, 3), pass_hat_k(4, 5, 5)))
    print()

    cal = judge_calibration(JUDGE_LABELS, HUMAN_LABELS)
    print("judge against human labels: agreement %.2f, kappa %.2f over %d cases"
          % (cal["agreement"], cal["kappa"], cal["cases"]))
    for item in cal["disagreements"]:
        print("  disagrees on %s: judge %s, human %s"
              % (item["case"], item["judge"], item["human"]))


if __name__ == "__main__":
    demo()
