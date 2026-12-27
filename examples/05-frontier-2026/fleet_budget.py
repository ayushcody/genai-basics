"""A fleet of agents with a budget, a concurrency cap and lease-based claims.

Runs offline, standard library only:

    python fleet_budget.py

Remote agents keep working while nobody watches, which turns one task into a
queue and a queue into a bill. This is the smallest governor that keeps a fleet
honest: a per task ceiling, a fleet ceiling, a cap on how many workers run at
once, and a claim table with leases so two workers never take the same job.
"""

from dataclasses import dataclass, field


class Halted(RuntimeError):
    """Raised when the governor stops the fleet. A halt is a state, not a crash."""


@dataclass
class FleetGovernor:
    per_task_ceiling: float
    fleet_ceiling: float
    max_concurrency: int
    lease_seconds: int = 900
    spend: dict = field(default_factory=dict)
    claims: dict = field(default_factory=dict)   # task -> (worker, expires_at)
    halted: bool = False
    halt_reason: str = ""
    reclaimed: int = 0
    refused: list = field(default_factory=list)

    def __post_init__(self):
        if self.max_concurrency * self.per_task_ceiling > self.fleet_ceiling:
            raise ValueError(
                "configuration cannot be safe: concurrency times per task ceiling "
                f"({self.max_concurrency} x {self.per_task_ceiling}) exceeds the fleet ceiling "
                f"({self.fleet_ceiling})"
            )

    def total_spend(self):
        return round(sum(self.spend.values()), 2)

    def active_claims(self, now):
        return {t: c for t, c in self.claims.items() if c[1] > now}

    def claim(self, task, worker, now):
        """Take a lease on a task, or explain why not."""
        if self.halted:
            return self._refuse(task, worker, "fleet halted: " + self.halt_reason)
        if len(self.active_claims(now)) >= self.max_concurrency:
            return self._refuse(task, worker, "concurrency cap reached")
        held = self.claims.get(task)
        if held and held[1] > now:
            return self._refuse(task, worker, f"held by {held[0]} until {held[1]}")
        if held and held[1] <= now:
            self.reclaimed += 1
        self.claims[task] = (worker, now + self.lease_seconds)
        return True, f"{worker} claimed {task}"

    def _refuse(self, task, worker, why):
        self.refused.append({"task": task, "worker": worker, "why": why})
        return False, why

    def release(self, task):
        self.claims.pop(task, None)

    def charge(self, task, amount):
        """Spend against a task. Halts the fleet on either ceiling."""
        if self.halted:
            raise Halted(self.halt_reason)
        spent = self.spend.get(task, 0.0) + amount
        if spent > self.per_task_ceiling:
            self.halt(f"task {task} passed its ceiling ({spent:.2f} > {self.per_task_ceiling:.2f})")
        if self.total_spend() + amount > self.fleet_ceiling:
            self.halt(f"fleet ceiling reached ({self.total_spend() + amount:.2f} > {self.fleet_ceiling:.2f})")
        self.spend[task] = round(spent, 2)
        return self.spend[task]

    def halt(self, reason):
        self.halted = True
        self.halt_reason = reason
        self.claims.clear()
        raise Halted(reason)

    def digest(self, accepted_changes):
        total = self.total_spend()
        return {
            "spend": total,
            "per_task": dict(sorted(self.spend.items())),
            "accepted_changes": accepted_changes,
            "cost_per_accepted_change": round(total / accepted_changes, 2) if accepted_changes else None,
            "reclaimed_leases": self.reclaimed,
            "refusals": len(self.refused),
            "halted": self.halted,
            "halt_reason": self.halt_reason,
        }


TASKS = ["t1", "t2", "t3", "t4", "t5"]


def run_demo():
    gov = FleetGovernor(per_task_ceiling=10.0, fleet_ceiling=30.0, max_concurrency=2, lease_seconds=60)
    now = 0

    print("claiming with two workers and a cap of two")
    for worker, task in [("w1", "t1"), ("w2", "t2")]:
        ok, msg = gov.claim(task, worker, now)
        print(f"  {msg}")

    print("\na worker releases its task, so the slot frees up but the other lease still stands")
    gov.release("t2")
    ok, msg = gov.claim("t1", "w2", now + 10)
    print(f"  {msg}")
    ok, msg = gov.claim("t3", "w2", now + 10)
    print(f"  {msg}")

    print("\na lease expires, so another worker may take the task")
    ok, msg = gov.claim("t1", "w3", now + 120)
    print(f"  {msg}")

    print("\nspending inside the ceiling")
    for amount in (3.0, 4.0):
        print(f"  t1 charged {amount}, task total {gov.charge('t1', amount)}")

    print("\nthe same task passes its own ceiling")
    try:
        gov.charge("t1", 4.0)
    except Halted as exc:
        print(f"  halted: {exc}")
    print(f"  fleet halted: {gov.halted}, claims cleared: {len(gov.claims)}")

    ok, msg = gov.claim("t4", "w1", now + 200)
    print(f"  a claim after the halt: {msg}")

    print("\nthe digest")
    for k, v in gov.digest(accepted_changes=2).items():
        print(f"  {k}: {v}")

    print("\na second fleet stops on the fleet ceiling instead")
    gov2 = FleetGovernor(per_task_ceiling=4.0, fleet_ceiling=10.0, max_concurrency=2)
    try:
        for task, amount in [("a", 4.0), ("b", 4.0), ("c", 4.0)]:
            gov2.claim(task, "w1", 0)
            gov2.charge(task, amount)
            print(f"  {task} charged {amount}, fleet total {gov2.total_spend()}")
    except Halted as exc:
        print(f"  halted: {exc}")

    print("\na fleet configured so it can never be safe")
    try:
        FleetGovernor(per_task_ceiling=10.0, fleet_ceiling=12.0, max_concurrency=2)
    except ValueError as exc:
        print(f"  refused at construction: {exc}")


if __name__ == "__main__":
    run_demo()
