"""What a task costs when thinking is on by default.

Runs offline, standard library only:

    python turn_budget.py

A token price is not a task price. Once reasoning is on by default, output
tokens dominate the bill, the same model at two effort settings can differ by
several times per task, and resuming a long run re-bills its earlier output as
input. This prices a task turn by turn, caps output per turn, and shows the
number that survives a budget: cost per accepted task.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Price:
    """Dollars per million tokens, as the vendor's pricing page states them."""

    name: str
    input_per_m: float
    output_per_m: float


@dataclass
class Turn:
    label: str
    input_tokens: int
    output_tokens: int


def turn_cost(price, turn):
    return (turn.input_tokens * price.input_per_m + turn.output_tokens * price.output_per_m) / 1e6


def task_cost(price, turns):
    return round(sum(turn_cost(price, t) for t in turns), 4)


def cost_per_accepted_task(price, turns, accept_rate):
    """The only per-task number worth comparing across models or effort levels."""
    if not 0 < accept_rate <= 1:
        raise ValueError("accept_rate must be in (0, 1]")
    return round(task_cost(price, turns) / accept_rate, 4)


def cap_output(turn, cap, retry_output=4000):
    """Cut a turn's output at a ceiling and pay for a second, tighter attempt.

    A cap does not just truncate: the retry carries the capped output back as
    input, so the capped turn costs the cap plus the retry. Returns
    (turns, truncated).
    """
    if turn.output_tokens <= cap:
        return [turn], False
    capped = Turn(turn.label + " (capped)", turn.input_tokens, cap)
    retry = Turn(turn.label + " (retry)", turn.input_tokens + cap, retry_output)
    return [capped, retry], True


def resume(price, turns, at_index, new_output):
    """Cost of resuming a task at a turn, with prior output re-billed as input.

    Resumable sessions keep the turn alive and charge the earlier output again
    as input when you continue. On a long task that is not a rounding error.
    """
    if not 0 < at_index <= len(turns):
        raise ValueError("at_index out of range")
    prior_output = sum(t.output_tokens for t in turns[:at_index])
    prior_input = sum(t.input_tokens for t in turns[:at_index])
    rebilled = Turn("resume input", prior_input + prior_output, 0)
    fresh = Turn("resume turn", prior_output + new_output, new_output)
    return {
        "rebilled_output_tokens": prior_output,
        "resume_cost": round(turn_cost(price, rebilled) + turn_cost(price, fresh), 4),
        "original_cost": task_cost(price, turns[:at_index]),
    }


class TurnBudget:
    """A ceiling per turn and per task, enforced before the next turn is sent."""

    def __init__(self, price, max_output_per_turn, max_cost_per_task):
        self.price = price
        self.max_output_per_turn = max_output_per_turn
        self.max_cost_per_task = max_cost_per_task
        self.spent = 0.0
        self.halted = ""

    def admit(self, turn):
        if self.halted:
            return False, self.halted
        if turn.output_tokens > self.max_output_per_turn:
            self.halted = (
                "turn output %d exceeds the per-turn ceiling %d"
                % (turn.output_tokens, self.max_output_per_turn)
            )
            return False, self.halted
        projected = self.spent + turn_cost(self.price, turn)
        if projected > self.max_cost_per_task:
            self.halted = "task would reach $%.4f, over its $%.2f ceiling" % (
                projected,
                self.max_cost_per_task,
            )
            return False, self.halted
        self.spent = round(projected, 6)
        return True, "admitted"


def effort_runs():
    """One task at three effort settings on the same model and the same price.

    Output lengths are illustrative, shaped by the December 2026 reports cited
    in chapter 44: a max-effort default averaging 277k output tokens per task
    against tens of thousands when effort is pinned.
    """
    base_input = [9000, 22000, 38000, 51000, 64000]
    return {
        "low": [Turn("t%d" % i, tok, 3600) for i, tok in enumerate(base_input, 1)],
        "medium": [Turn("t%d" % i, tok, 9600) for i, tok in enumerate(base_input, 1)],
        "max": [Turn("t%d" % i, tok, 55400) for i, tok in enumerate(base_input, 1)],
    }


def demo():
    flash = Price("cheap-per-token", 0.30, 1.20)
    flagship = Price("expensive-per-token", 4.00, 20.00)
    runs = effort_runs()
    accept = {"low": 0.62, "medium": 0.78, "max": 0.84}

    print("Same model, same price, three effort settings")
    print("%-8s %10s %12s %12s %14s" % ("effort", "out tok", "task $", "accept", "$/accepted"))
    for name, turns in runs.items():
        out = sum(t.output_tokens for t in turns)
        print(
            "%-8s %10d %12.4f %12.2f %14.4f"
            % (name, out, task_cost(flash, turns), accept[name], cost_per_accepted_task(flash, turns, accept[name]))
        )
    print()
    print("The same 'max' run on a model that costs 13x more per output token")
    print("  cheap   $%.4f per task" % task_cost(flash, runs["max"]))
    print("  flagship $%.4f per task" % task_cost(flagship, runs["max"]))
    print("  flagship at medium effort: $%.4f per task"
          % task_cost(flagship, runs["medium"]))
    print()

    capped, truncated = cap_output(runs["max"][3], cap=20000)
    print("Turn 4 at max effort: %d output tokens, truncated=%s" % (runs["max"][3].output_tokens, truncated))
    print("  uncapped: $%.4f" % task_cost(flash, [runs["max"][3]]))
    print("  capped plus retry: $%.4f" % task_cost(flash, capped))
    print()

    r = resume(flash, runs["max"], at_index=4, new_output=9600)
    print("Resuming the max run at turn 4")
    print("  prior output re-billed as input: %d tokens" % r["rebilled_output_tokens"])
    print("  resume costs $%.4f against $%.4f for the turns it replaces"
          % (r["resume_cost"], r["original_cost"]))
    print()

    budget = TurnBudget(flash, max_output_per_turn=60000, max_cost_per_task=0.25)
    for turn in runs["max"]:
        ok, why = budget.admit(turn)
        print("  %-4s %-60s spent $%.4f" % (turn.label, why, budget.spent))
        if not ok:
            break


if __name__ == "__main__":
    demo()
