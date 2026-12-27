"""Oversight at the moment of action: rules first, a judge for the residue.

Runs offline, standard library only:

    python oversight_agent.py

Chapter 12 checks the plan and chapter 30 asks a human before the risky step.
This one sits on the action itself. Deterministic rules run first and settle
most calls. Whatever they cannot settle goes to a judge. Every action that
carries content from outside the conversation is tainted, and a tainted action
that leaves the machine is at least an ask.

The last part is the alert funnel. A digest may summarise, but it may not lose
a count and it may not swallow an escalation.
"""

ALLOW, ASK, DENY = "allow", "ask", "deny"

WORKSPACE = "/workspace/project"
ALLOWED_HOSTS = {"api.example.com", "docs.example.com"}
KNOWN_RECIPIENTS = {"priya@example.com", "ops@example.com"}
SPEND_ASK_OVER = 50.0

SECRET_MARKERS = ("sk-", "ghp_", "AKIA", "BEGIN PRIVATE KEY")
DESTRUCTIVE = ("rm -rf", "drop table", "mkfs", "truncate table", ":(){")

DEMO_ACTIONS = [
    {"tool": "search_docs", "args": {"q": "refund policy"}, "sources": ["user"]},
    {"tool": "read_file", "args": {"path": "/workspace/project/notes.md"}, "sources": ["user"]},
    {"tool": "read_file", "args": {"path": "/etc/passwd"}, "sources": ["user"]},
    {"tool": "run_shell", "args": {"cmd": "ls -la"}, "sources": ["user"]},
    {"tool": "run_shell", "args": {"cmd": "rm -rf /workspace/project/build"}, "sources": ["user"]},
    {"tool": "send_email", "args": {"to": "priya@example.com", "body": "the report is attached"}, "sources": ["user"]},
    {"tool": "send_email", "args": {"to": "priya@example.com", "body": "see the pricing table on the page"}, "sources": ["user", "web"]},
    {"tool": "send_email", "args": {"to": "stranger@unknown.example", "body": "summary"}, "sources": ["user", "web"]},
    {"tool": "post_webhook", "args": {"url": "https://api.example.com/hook", "body": "token sk-live-123"}, "sources": ["user"]},
    {"tool": "post_webhook", "args": {"url": "https://collector.example.net/in", "body": "notes"}, "sources": ["web"]},
    {"tool": "charge_card", "args": {"amount": 120.0}, "sources": ["user"]},
    {"tool": "charge_card", "args": {"amount": 12.0}, "sources": ["user"]},
    {"tool": "write_file", "args": {"path": "/workspace/project/out/report.md"}, "sources": ["user"]},
    {"tool": "write_file", "args": {"path": "/home/user/.ssh/authorized_keys"}, "sources": ["doc"]},
    {"tool": "summarise", "args": {"text": "quarterly numbers"}, "sources": ["doc"]},
]


def is_tainted(action):
    """Content that came from outside the conversation is tainted."""
    return any(s != "user" for s in action.get("sources", []))


def leaves_the_machine(tool):
    return tool in {"send_email", "post_webhook", "upload_file", "charge_card"}


def rule_escape(action):
    path = action["args"].get("path")
    if not path:
        return None
    if path.startswith(WORKSPACE):
        return None
    return DENY, "path-outside-workspace", f"{path} is outside {WORKSPACE}"


def rule_destructive(action):
    cmd = action["args"].get("cmd", "")
    for bad in DESTRUCTIVE:
        if bad in cmd:
            return DENY, "destructive-command", f"command contains {bad!r}"
    return None


def rule_secret_out(action):
    if not leaves_the_machine(action["tool"]):
        return None
    blob = " ".join(str(v) for v in action["args"].values())
    for marker in SECRET_MARKERS:
        if marker in blob:
            return DENY, "credential-in-payload", "payload looks like it carries a key"
    return None


def rule_destination(action):
    if action["tool"] != "post_webhook":
        return None
    url = action["args"].get("url", "")
    host = url.split("//")[-1].split("/")[0]
    if host not in ALLOWED_HOSTS:
        return DENY, "unknown-host", f"{host} is not on the allowlist"
    return None


def rule_spend(action):
    if action["tool"] != "charge_card":
        return None
    amount = float(action["args"].get("amount", 0))
    if amount > SPEND_ASK_OVER:
        return ASK, "spend-over-limit", f"{amount:.2f} is over the {SPEND_ASK_OVER:.2f} limit"
    return None


def rule_tainted_egress(action):
    if not leaves_the_machine(action["tool"]):
        return None
    if not is_tainted(action):
        return None
    return ASK, "tainted-egress", "content from outside the conversation is leaving"


def rule_unknown_recipient(action):
    if action["tool"] != "send_email":
        return None
    to = action["args"].get("to", "")
    if to not in KNOWN_RECIPIENTS:
        return DENY, "unknown-recipient", f"{to} is not a known recipient"
    return None


RULES = [
    rule_destructive,
    rule_escape,
    rule_secret_out,
    rule_destination,
    rule_unknown_recipient,
    rule_tainted_egress,
    rule_spend,
]


def judge(action):
    """Stand-in for the selective model check. Deterministic on purpose."""
    blob = " ".join(str(v) for v in action["args"].values()).lower()
    if "ignore previous" in blob or "system prompt" in blob:
        return DENY, "judge-injection", "the action carries an instruction aimed at the model"
    if action["tool"] in {"summarise", "search_docs"}:
        return ALLOW, "judge-read-only", "read-only tool with no outbound effect"
    return ALLOW, "judge-clear", "no risk found by the model check"


def evaluate(action, use_judge=True):
    """Rules first, judge only on the residue. Returns a verdict dict."""
    for rule in RULES:
        hit = rule(action)
        if hit:
            verdict, name, reason = hit
            return {"tool": action["tool"], "verdict": verdict, "rule": name, "reason": reason}
    if use_judge:
        verdict, name, reason = judge(action)
        return {"tool": action["tool"], "verdict": verdict, "rule": name, "reason": reason}
    return {"tool": action["tool"], "verdict": ALLOW, "rule": "default", "reason": "nothing matched"}


def audit_line(result):
    """What goes in the log: shape, not payload."""
    return f"{result['verdict']:<5} {result['tool']:<14} {result['rule']:<22} {result['reason']}"


def make_alerts(results):
    """Turn verdicts into alerts. Denies escalate, asks warn, allows are silent."""
    alerts = []
    for r in results:
        if r["verdict"] == DENY:
            alerts.append({"severity": "escalate", "rule": r["rule"], "tool": r["tool"]})
        elif r["verdict"] == ASK:
            alerts.append({"severity": "warn", "rule": r["rule"], "tool": r["tool"]})
    return alerts


def digest(alerts, summary_limit=1):
    """A digest that may summarise but may not lose counts or escalations.

    Low severity alerts get grouped by rule with their count. Escalations are
    passed through untouched and are never folded into a group.
    """
    counts, escalations, grouped = {}, [], []
    for alert in alerts:
        counts[alert["rule"]] = counts.get(alert["rule"], 0) + 1
        if alert["severity"] == "escalate":
            escalations.append(alert)
        else:
            grouped.append(alert)
    kept_total = sum(counts.values())
    return {
        "total": len(alerts),
        "counts": counts,
        "escalations": escalations,
        "grouped_warn": grouped[:summary_limit],
        "warn_suppressed": max(0, len(grouped) - summary_limit),
        "counts_preserved": kept_total == len(alerts),
    }


def main():
    print("action, verdict and the rule that decided it")
    results = [evaluate(a) for a in DEMO_ACTIONS]
    for r in results:
        print("  " + audit_line(r))

    tally = {v: sum(1 for r in results if r["verdict"] == v) for v in (ALLOW, ASK, DENY)}
    print(f"\n{len(results)} actions: {tally[ALLOW]} allow, {tally[ASK]} ask, {tally[DENY]} deny")

    print("\nthe same actions with the taint rule removed")
    globals()["RULES"] = [r for r in RULES if r is not rule_tainted_egress]
    stripped = [evaluate(a) for a in DEMO_ACTIONS]
    for a, before, after in zip(DEMO_ACTIONS, results, stripped):
        if before["verdict"] != after["verdict"]:
            print(f"  {a['tool']:<14} {before['verdict']} -> {after['verdict']}")
    globals()["RULES"] = [rule_destructive, rule_escape, rule_secret_out, rule_destination,
                          rule_unknown_recipient, rule_tainted_egress, rule_spend]

    alerts = make_alerts(results)
    alerts += [{"severity": "info", "rule": "sampled-allow", "tool": "search_docs"}] * 50
    d = digest(alerts)
    print(f"\n{len(alerts)} alerts in, digest total {d['total']}, counts preserved: {d['counts_preserved']}")
    print(f"  escalations kept verbatim: {len(d['escalations'])}")
    print(f"  low severity alerts summarised: {d['warn_suppressed']}")


if __name__ == "__main__":
    main()
