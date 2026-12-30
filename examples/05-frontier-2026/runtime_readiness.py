"""What a managed agent runtime has to answer before you build on it.

Runs offline, standard library only:

    python runtime_readiness.py

A managed runtime takes the agent loop off your hands: it calls the model, keeps
the session, dispatches tools. What it does not automatically give you is a
per-user identity, a turn that survives a failure, or a way to see what
happened. This scores a candidate runtime against hard gates and soft ones, then
simulates one failed turn to show what "not durable" costs in duplicate work.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Gate:
    key: str
    question: str
    hard: bool


GATES = [
    Gate(
        "per_user_identity",
        "Does every tool call run under the end user's identity, not one shared role?",
        True,
    ),
    Gate(
        "durable_turns",
        "Does a failed turn resume from its last completed step?",
        True,
    ),
    Gate(
        "no_duplicate_side_effects",
        "Can a retried step repeat a write, a charge or a send?",
        True,
    ),
    Gate(
        "region_pin",
        "Do the session and its data stay in a region you can name?",
        True,
    ),
    Gate(
        "egress_allowlist",
        "Can the tool environment reach only the hosts you listed?",
        True,
    ),
    Gate(
        "trajectory_export",
        "Can you export the full trajectory, including tool arguments?",
        False,
    ),
    Gate(
        "prompt_ownership",
        "Do prompts, tool schemas and evals live in your repo, not a vendor console?",
        False,
    ),
]


def assess(profile):
    """Score a runtime profile: {gate_key: True | False | 'note'}."""
    unknown = [g.key for g in GATES if g.key not in profile]
    if unknown:
        raise ValueError("profile is missing gates: " + ", ".join(unknown))
    blockers, warnings = [], []
    for gate in GATES:
        answer = profile[gate.key]
        if answer is True:
            continue
        note = answer if isinstance(answer, str) else ""
        entry = {"gate": gate.key, "question": gate.question, "note": note}
        (blockers if gate.hard else warnings).append(entry)
    if blockers:
        verdict = "blocked"
    elif warnings:
        verdict = "conditional"
    else:
        verdict = "ready"
    return {
        "verdict": verdict,
        "blockers": blockers,
        "warnings": warnings,
        "passed": len(GATES) - len(blockers) - len(warnings),
        "total": len(GATES),
    }


STEPS = [("search", "read"), ("charge", "write"), ("send_email", "write")]


def simulate_failed_turn(durable, idempotent, fail_at="charge"):
    """One turn that fails on a write, under a durable and a non-durable runtime.

    A timeout on a write is ambiguous: it may have landed. Retrying the step
    repeats it unless the tool takes an idempotency key.
    """
    calls = []
    duplicates = 0
    may_have_landed = set()
    failed_once = False

    def run(step, key=None):
        nonlocal duplicates, failed_once
        name, kind = step
        calls.append(name if key is None else "%s[%s]" % (name, key))
        if kind == "write" and name in may_have_landed:
            if not idempotent:
                duplicates += 1
                return "duplicated"
            return "deduplicated"
        if kind == "write":
            may_have_landed.add(name)
        if name == fail_at and not failed_once:
            failed_once = True
            raise TimeoutError("%s timed out; the write may or may not have landed" % name)
        return "ok"

    def step_for(step):
        return "task-1" if idempotent and step[1] == "write" else None

    resumed_from = "start"
    try:
        for step in STEPS:
            run(step, step_for(step))
    except TimeoutError:
        if durable:
            resumed_from = fail_at
            index = [s[0] for s in STEPS].index(fail_at)
            for step in STEPS[index:]:
                run(step, step_for(step))
        else:
            resumed_from = "start"
            for step in STEPS:
                run(step, step_for(step))

    return {
        "durable": durable,
        "idempotent": idempotent,
        "resumed_from": resumed_from,
        "tool_calls": len(calls),
        "duplicate_side_effects": duplicates,
        "trace": calls,
    }


MANAGED = {
    "per_user_identity": "one service role for every session",
    "durable_turns": "a failed turn starts again from the first step",
    "no_duplicate_side_effects": False,
    "region_pin": True,
    "egress_allowlist": "the tool host can reach the open internet",
    "trajectory_export": True,
    "prompt_ownership": "prompts live in the vendor console",
}

SELF_HOSTED = {
    "per_user_identity": True,
    "durable_turns": True,
    "no_duplicate_side_effects": True,
    "region_pin": "one region today, no pin in the deploy config",
    "egress_allowlist": True,
    "trajectory_export": True,
    "prompt_ownership": True,
}


def demo():
    for name, profile in (("managed runtime", MANAGED), ("your own runner", SELF_HOSTED)):
        r = assess(profile)
        print("%s: %s (%d of %d gates passed)" % (name, r["verdict"].upper(), r["passed"], r["total"]))
        for b in r["blockers"]:
            print("  BLOCKER  %-28s %s" % (b["gate"], b["note"] or b["question"]))
        for w in r["warnings"]:
            print("  warning  %-28s %s" % (w["gate"], w["note"] or w["question"]))
        print()

    print("One turn, a timeout on the charge, four runtime shapes")
    print("%-9s %-11s %-12s %6s %11s" % ("durable", "idempotent", "resumed", "calls", "duplicates"))
    for durable in (True, False):
        for idempotent in (True, False):
            r = simulate_failed_turn(durable, idempotent)
            print(
                "%-9s %-11s %-12s %6d %11d"
                % (durable, idempotent, r["resumed_from"], r["tool_calls"], r["duplicate_side_effects"])
            )
    print()
    print("Trace, non-durable and not idempotent:", simulate_failed_turn(False, False)["trace"])


if __name__ == "__main__":
    demo()
