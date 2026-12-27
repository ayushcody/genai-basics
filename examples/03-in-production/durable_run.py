"""A journal-backed agent runner that survives a crash.

Runs offline, no dependencies:

    python durable_run.py

The journal, not the process, is the state. A step is written as `started`
before its effect and `done` after it, so a crash leaves a step you can check
instead of a step you have to guess about. Side-effecting tools carry an
idempotency key, because the dangerous window is the crash between the effect
and the journal write.
"""

import hashlib
import json


class JournalCorrupt(Exception):
    """A journal that cannot be trusted. Never restart from one."""


class Crash(Exception):
    """Simulated process death."""


def _checksum(step, status, result):
    blob = json.dumps([step, status, result], sort_keys=True).encode()
    return hashlib.sha1(blob).hexdigest()[:12]


class Journal:
    """Append-only rows, each one checksummed."""

    def __init__(self, rows=None):
        self.rows = []
        if rows:
            for row in rows:
                expected = _checksum(row.get("step"), row.get("status"), row.get("result"))
                if row.get("checksum") != expected:
                    raise JournalCorrupt("row for step %r failed its checksum" % row.get("step"))
                self.rows.append(dict(row))

    def append(self, step, status, result=None):
        self.rows.append({"step": step, "status": status, "result": result,
                          "checksum": _checksum(step, status, result)})

    def status(self, step):
        for row in reversed(self.rows):
            if row["step"] == step:
                return row["status"]
        return None

    def result(self, step):
        for row in reversed(self.rows):
            if row["step"] == step and row["status"] == "done":
                return row["result"]
        return None

    def steps_with(self, status):
        return [row["step"] for row in self.rows if row["status"] == status]


class Ledger:
    """The outside world: charges keyed by idempotency key, so retries are free."""

    def __init__(self):
        self.charges = {}

    def pay(self, amount, idempotency_key):
        if idempotency_key in self.charges:
            return {"charged": self.charges[idempotency_key], "replayed": True}
        self.charges[idempotency_key] = amount
        return {"charged": amount, "replayed": False}

    @property
    def total(self):
        return sum(self.charges.values())


class Runner:
    def __init__(self, journal, ledger, ceiling=5.0, run_id="run-1",
                 crash_after=None, crash_after_effect=None):
        self.journal = journal
        self.ledger = ledger
        self.ceiling = ceiling
        self.run_id = run_id
        self.crash_after = crash_after
        self.crash_after_effect = crash_after_effect
        self.skipped = []
        self.calls = 0
        self.spent = 0.0

    def _execute(self, step):
        self.calls += 1
        if step["kind"] == "pay":
            key = "%s:%s" % (self.run_id, step["id"])
            out = self.ledger.pay(step["amount"], key)
            if self.crash_after_effect == step["id"]:
                raise Crash("died after the effect, before the journal write")
            return out
        return {"ok": True}

    def run(self, steps, decisions=None):
        decisions = decisions or {}
        by_id = {s["id"]: s for s in steps}
        self.spent = sum(by_id[s]["cost"] for s in self.journal.steps_with("done"))
        for step in steps:
            state = self.journal.status(step["id"])
            if state == "done":
                self.skipped.append(step["id"])
                continue
            if state == "parked":
                if step["id"] not in decisions:
                    return {"status": "parked", "step": step["id"], "spent": self.spent,
                        "skipped": list(self.skipped)}
                self.journal.append(step["id"], "done", {"decision": decisions[step["id"]]})
                continue
            if self.spent + step["cost"] > self.ceiling:
                self.journal.append(step["id"], "halted", {"reason": "spend ceiling"})
                return {"status": "halted", "step": step["id"], "spent": self.spent}
            if step["kind"] == "approval" and step["id"] not in decisions:
                self.journal.append(step["id"], "parked", None)
                return {"status": "parked", "step": step["id"], "spent": self.spent,
                        "skipped": list(self.skipped)}
            self.journal.append(step["id"], "started")       # intent first
            result = self._execute(step)
            self.spent += step["cost"]
            self.journal.append(step["id"], "done", result)  # then the result
            if self.crash_after == step["id"]:
                raise Crash("died after step %s" % step["id"])
        return {"status": "done", "spent": self.spent, "calls": self.calls,
                "skipped": list(self.skipped), "charges": self.ledger.total}


STEPS = [
    {"id": "s1", "kind": "think", "cost": 1.0},
    {"id": "s2", "kind": "think", "cost": 1.0},
    {"id": "s3", "kind": "pay", "cost": 1.0, "amount": 20.0},
    {"id": "s4", "kind": "approval", "cost": 1.0},
    {"id": "s5", "kind": "notify", "cost": 1.0},
    {"id": "s6", "kind": "think", "cost": 1.0},
    {"id": "s7", "kind": "think", "cost": 1.0},
]


def demo():
    print("crash after step 2, resume:")
    journal, ledger = Journal(), Ledger()
    first = Runner(journal, ledger, ceiling=100, crash_after="s2")
    try:
        first.run(STEPS)
    except Crash as exc:
        print("  died:", exc)
    second = Runner(journal, ledger, ceiling=100)
    out = second.run(STEPS)
    print("  resumed:", out)
    print("  journal:", [(r["step"], r["status"]) for r in journal.rows])
    print()

    print("crash between the charge and the journal write:")
    journal, ledger = Journal(), Ledger()
    runner = Runner(journal, ledger, ceiling=100, crash_after_effect="s3")
    try:
        runner.run(STEPS)
    except Crash as exc:
        print("  died:", exc)
    print("  charges so far:", ledger.total)
    runner = Runner(journal, ledger, ceiling=100)
    out = runner.run(STEPS)
    print("  resumed:", out)
    print("  charges after resume:", ledger.total, "(the idempotency key absorbed the retry)")
    print()

    print("spend ceiling of 5.0:")
    journal, ledger = Journal(), Ledger()
    out = Runner(journal, ledger, ceiling=5.0).run(STEPS, decisions={"s4": "approve"})
    print(" ", out)
    print()

    print("a parked approval:")
    journal, ledger = Journal(), Ledger()
    runner = Runner(journal, ledger, ceiling=100)
    out = runner.run(STEPS)
    print("  first pass:", out)
    out = Runner(journal, ledger, ceiling=100).run(STEPS, decisions={"s4": "approve"})
    print("  after the decision:", out)
    print("  decision in the journal:", journal.result("s4"))
    print()

    print("a corrupted journal:")
    broken = [dict(row) for row in journal.rows]
    broken[3]["result"] = {"ok": False}
    try:
        Journal(broken)
    except JournalCorrupt as exc:
        print("  refused:", exc)


if __name__ == "__main__":
    demo()
