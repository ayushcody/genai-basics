"""A policy check that runs before an agent's tool call. (Chapter 12)

The model proposes a call; this code decides allow, deny or needs_approval and
records the decision. No dependencies, no API key.
"""

POLICY = {
    # tool name: (risk, validator)
    "read_note": ("low", lambda a: isinstance(a.get("name"), str) and "/" not in a["name"] and ".." not in a["name"]),
    "send_email": ("high", lambda a: isinstance(a.get("to"), str) and "@" in a["to"]),
    "transfer": ("high", lambda a: isinstance(a.get("amount"), (int, float)) and 0 < a["amount"] <= 100),
}


def check(tool, args, approved=False, log=None):
    """Return ("allow" | "deny" | "needs_approval", reason) and append to log."""
    if tool not in POLICY:
        decision = ("deny", "unknown tool")
    else:
        risk, valid = POLICY[tool]
        if not valid(args):
            decision = ("deny", "invalid arguments")
        elif risk == "high" and not approved:
            decision = ("needs_approval", "high-risk action")
        else:
            decision = ("allow", "ok")
    if log is not None:
        log.append({"tool": tool, "args": args, "decision": decision[0], "reason": decision[1]})
    return decision


if __name__ == "__main__":
    log = []
    print(check("read_note", {"name": "todo"}, log=log))
    print(check("read_note", {"name": "../secrets"}, log=log))
    print(check("send_email", {"to": "a@example.com"}, log=log))
    print(check("send_email", {"to": "a@example.com"}, approved=True, log=log))
    print(check("transfer", {"amount": 5000}, approved=True, log=log))
    print(check("delete_all", {}, log=log))
    print(f"{len(log)} decisions logged")
