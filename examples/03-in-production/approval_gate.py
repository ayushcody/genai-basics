"""Asking a person before an agent acts: what to ask, and how to keep the answer honest.

Runs offline, no dependencies:

    python approval_gate.py

An approval is not a yes or no in a chat window. It is a token bound to one
exact action with one exact set of arguments, it expires, it can be used once,
and it fails closed. Get any of those wrong and the approval becomes a rubber
stamp that also leaks: the user approves "send the summary" and the agent sends
the summary to a different address.
"""

import hashlib
import json

# Money above this needs a named approver rather than the routine queue.
LIMITS = {"charge": 500.0}


def classify(action, args):
    """Risk from the action and its arguments, not from the model's opinion."""
    if action.startswith("read_"):
        return "low"
    if action == "send_email":
        return "medium"
    if action == "charge":
        try:
            amount = float(args.get("amount", 0))
        except (TypeError, ValueError):
            return "high"
        return "medium" if amount <= LIMITS["charge"] else "high"
    # delete, refund, transfer, and anything you did not think of
    return "high"


def canonical(args):
    """One stable string for one set of arguments, so a change is visible."""
    return json.dumps(args, sort_keys=True, separators=(",", ":"))


def digest(action, args):
    return hashlib.sha1(("%s|%s" % (action, canonical(args))).encode()).hexdigest()[:16]


def _group_key(args):
    """Same action on the same target is one question, not three."""
    target = args.get("to") or args.get("account") or args.get("path") or ""
    if "@" in str(target):
        return str(target).split("@")[-1]
    return str(target)


def describe(action, args):
    """What the approver has to see to answer honestly."""
    if action == "send_email":
        return "Send email to %s, subject %r" % (args.get("to"), args.get("subject"))
    if action == "charge":
        return "Charge %s %s to %s" % (args.get("amount"), args.get("currency", ""), args.get("account"))
    if action.startswith("delete_"):
        return "Delete %s" % args.get("path")
    return "%s %s" % (action, canonical(args))


class Gate:
    """A queue of pending approvals with tokens that cannot be reused or widened."""

    def __init__(self, ttl_seconds=300):
        self.ttl = ttl_seconds
        self.requests = {}
        self.order = []
        self.interruptions = 0

    def submit(self, action, args, now, undo=None):
        risk = classify(action, args)
        token = "ap-" + digest(action, args)
        request = {
            "token": token,
            "action": action,
            "args": dict(args),
            "args_hash": digest(action, args),
            "risk": risk,
            "summary": describe(action, args),
            "undo": undo or "not reversible",
            "deadline": now + self.ttl,
            "decision": "auto" if risk == "low" else "pending",
            "executed": False,
        }
        self.requests[token] = request
        self.order.append(token)
        if risk != "low":
            self.interruptions += 1
        return request

    def pending(self, now=None):
        return [self.requests[t] for t in self.order
                if self.requests[t]["decision"] == "pending"
                and (now is None or now <= self.requests[t]["deadline"])]

    def batches(self, now=None):
        """Group the queue so one prompt can cover several actions of the same shape."""
        groups = {}
        for request in self.pending(now):
            key = (request["action"], _group_key(request["args"]))
            groups.setdefault(key, []).append(request)
        return list(groups.values())

    def approve_batch(self, requests, decision, now):
        """One answer, several tokens. Each token still guards its own arguments."""
        return [self.decide(request["token"], decision, now) for request in requests]

    def decide(self, token, decision, now):
        request = self.requests.get(token)
        if request is None:
            return "unknown approval"
        if request["decision"] in ("approved", "denied"):
            return "already decided"
        if now > request["deadline"]:
            request["decision"] = "expired"
            return "expired, denied by default"
        request["decision"] = "approved" if decision == "approve" else "denied"
        return request["decision"]

    def execute(self, token, args, now):
        """Run the action only if this token approved exactly these arguments."""
        request = self.requests.get(token)
        if request is None:
            return {"ok": False, "reason": "unknown approval"}
        if request["executed"]:
            return {"ok": False, "reason": "already executed"}
        if request["decision"] == "pending":
            return {"ok": False, "reason": "not approved yet"}
        if request["decision"] in ("denied", "expired"):
            return {"ok": False, "reason": "denied"}
        if now > request["deadline"]:
            request["decision"] = "expired"
            return {"ok": False, "reason": "approval expired"}
        if digest(request["action"], args) != request["args_hash"]:
            return {"ok": False, "reason": "approved for different arguments"}
        request["executed"] = True
        return {"ok": True, "reason": "executed", "action": request["action"], "args": args}


def demo():
    gate = Gate(ttl_seconds=300)
    t0 = 1_000_000

    print("A read needs no approval")
    read = gate.submit("read_file", {"path": "/tmp/report.csv"}, now=t0)
    print("  risk:", read["risk"], " decision:", read["decision"])
    print("  execute:", gate.execute(read["token"], read["args"], now=t0)["reason"])
    print()

    print("A small charge: one question, then one use")
    charge = gate.submit("charge", {"amount": 120, "currency": "USD", "account": "acct_1"},
                         now=t0, undo="refund within 24 hours")
    print("  summary shown:", charge["summary"])
    print("  undo path:", charge["undo"])
    print("  before approval:", gate.execute(charge["token"], charge["args"], now=t0)["reason"])
    print("  decision:", gate.decide(charge["token"], "approve", now=t0 + 30))
    print("  execute:", gate.execute(charge["token"], charge["args"], now=t0 + 40)["reason"])
    print("  execute again:", gate.execute(charge["token"], charge["args"], now=t0 + 50)["reason"])
    print()

    print("An approval cannot be widened to different arguments")
    mail = gate.submit("send_email", {"to": "ops@example.com", "subject": "Weekly summary"},
                       now=t0)
    gate.decide(mail["token"], "approve", now=t0 + 10)
    widened = {"to": "everyone@example.com", "subject": "Weekly summary"}
    print("  approved:", mail["summary"])
    print("  try to send elsewhere:", gate.execute(mail["token"], widened, now=t0 + 20)["reason"])
    print()

    print("No answer before the deadline is a no")
    big = gate.submit("charge", {"amount": 5000, "currency": "USD", "account": "acct_1"}, now=t0)
    print("  risk:", big["risk"], " deadline in", big["deadline"] - t0, "seconds")
    print("  decision:", gate.decide(big["token"], "approve", now=t0 + 400))
    print("  execute:", gate.execute(big["token"], big["args"], now=t0 + 401)["reason"])
    print()

    print("Three emails, one interruption")
    gate2 = Gate()
    for i in range(3):
        gate2.submit("send_email", {"to": "customer%d@example.com" % i, "subject": "Your order"},
                     now=t0)
    groups = gate2.batches(now=t0)
    print("  queued:", len(gate2.pending(now=t0)), " prompts:", len(groups))
    print("  one prompt covers:", [r["args"]["to"] for r in groups[0]])
    print("  decisions:", gate2.approve_batch(groups[0], "approve", now=t0 + 60))
    print("  each token still executes only its own arguments:")
    print("   ", gate2.execute(groups[0][0]["token"], groups[0][0]["args"], now=t0 + 70)["reason"],
          "/", gate2.execute(groups[0][1]["token"], groups[0][0]["args"], now=t0 + 80)["reason"])


if __name__ == "__main__":
    demo()
