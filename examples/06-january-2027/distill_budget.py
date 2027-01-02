"""Distillation budget: what the labels cost, when the switch pays, and whether your
eval set can tell the student from the teacher.

Runs offline, standard library only:

    python distill_budget.py

Three questions decide whether distilling is worth it: can you afford to label the
recorded decisions, how many requests does the cheaper model have to serve before
the one-off costs are repaid, and is your evaluation big enough to show the student
is better rather than luckier. The last one is the one teams skip.
"""

import math


def wilson(successes, n, z=1.96):
    """Wilson score interval for a proportion. Honest at small n, unlike p +/- z*sqrt(p(1-p)/n)."""
    if n <= 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - margin), min(1.0, centre + margin))


def separates(successes_a, n_a, successes_b, n_b, z=1.96):
    """True when the two intervals do not overlap, so the difference is worth believing."""
    lo_a, hi_a = wilson(successes_a, n_a, z)
    lo_b, hi_b = wilson(successes_b, n_b, z)
    return hi_a < lo_b or hi_b < lo_a


class Teacher:
    """A large model you pay per token."""

    def __init__(self, name, price_in, price_out, in_tokens, out_tokens):
        self.name = name
        self.price_in = price_in
        self.price_out = price_out
        self.in_tokens = in_tokens
        self.out_tokens = out_tokens

    def cost_per_call(self):
        return (self.in_tokens * self.price_in + self.out_tokens * self.price_out) / 1e6

    def label_cost(self, decisions):
        return decisions * self.cost_per_call()


class Student:
    """A small model you serve yourself."""

    def __init__(self, name, cost_per_1000, latency_ms):
        self.name = name
        self.cost_per_1000 = cost_per_1000
        self.latency_ms = latency_ms


# Illustrative prices and shapes; swap in your own.
TEACHER = Teacher("frontier", price_in=1.0, price_out=5.0, in_tokens=1800, out_tokens=120)
STUDENT = Student("tuned 8B", cost_per_1000=0.12, latency_ms=420)
TEACHER_LATENCY_MS = 1050


def one_off_costs(teacher, decisions, train_gpu_hours, gpu_price, eval_calls):
    """Labels, training and evaluation. The last one is the one people forget."""
    labels = teacher.label_cost(decisions)
    train = train_gpu_hours * gpu_price
    evaluation = teacher.label_cost(eval_calls) if eval_calls else 0.0
    return {"labels": labels, "training": train, "evaluation": evaluation,
            "total": labels + train + evaluation}


def saving_per_decision(teacher, student):
    return (teacher.cost_per_call() * 1000 - student.cost_per_1000) / 1000


def break_even_decisions(total_cost, saving):
    if saving <= 0:
        return float("inf")
    return total_cost / saving


def demo():
    decisions = 11_600
    costs = one_off_costs(TEACHER, decisions, train_gpu_hours=2.0, gpu_price=0.50, eval_calls=880)
    print("One-off costs to distil %d recorded decisions" % decisions)
    for k in ("labels", "training", "evaluation", "total"):
        print("  %-11s $%.2f" % (k, costs[k]))
    print()

    saving = saving_per_decision(TEACHER, STUDENT)
    print("Per-decision economics")
    print("  teacher  $%.4f per decision, %d ms" % (TEACHER.cost_per_call(), TEACHER_LATENCY_MS))
    print("  student  $%.4f per decision, %d ms" % (STUDENT.cost_per_1000 / 1000, STUDENT.latency_ms))
    print("  saving   $%.4f per decision" % saving)
    print("  break-even at %s decisions" % "{:,.0f}".format(break_even_decisions(costs["total"], saving)))
    print()

    print("Monthly saving by decision volume")
    for volume in (10_000, 100_000, 1_000_000):
        monthly = volume * saving
        payback = break_even_decisions(costs["total"], saving) / volume
        print("  %9s decisions  $%8.2f a month  repaid in %.2f months"
              % ("{:,.0f}".format(volume), monthly, payback))
    print()

    print("Can the eval set tell the student from the teacher's own noise?")
    cases = [
        ("student 0.913 vs teacher floor 0.727", 0.913, 880, 0.727, 150),
        ("student 0.913 vs teacher floor 0.727, small eval", 0.913, 60, 0.727, 30),
        ("student 0.863 vs student 0.913", 0.863, 880, 0.913, 880),
    ]
    for name, pa, na, pb, nb in cases:
        a, b = round(pa * na), round(pb * nb)
        lo_a, hi_a = wilson(a, na)
        lo_b, hi_b = wilson(b, nb)
        verdict = "separated" if separates(a, na, b, nb) else "OVERLAPPING, not shown"
        print("  %-48s %s" % (name, verdict))
        print("      A %.3f [%.3f, %.3f]  B %.3f [%.3f, %.3f]" % (pa, lo_a, hi_a, pb, lo_b, hi_b))
    print()

    print("Sample size needed to separate 0.91 from 0.86 at 95% confidence")
    for n in (100, 300, 500, 1000, 2000):
        a = round(0.91 * n)
        b = round(0.86 * n)
        print("  n=%-5d %s" % (n, "separated" if separates(a, n, b, n) else "still overlapping"))


if __name__ == "__main__":
    demo()
