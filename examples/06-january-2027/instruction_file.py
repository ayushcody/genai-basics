"""Instruction file: what it costs on every turn, and which of its rules nobody checks.

Runs offline, standard library only:

    python instruction_file.py

An instruction file (AGENTS.md, CLAUDE.md, a rules directory) is not read once. It is
in context on every turn of every run, so its length is a per-turn cost and its
untested rules are a per-run risk. This module prices the file, compares lengths the
way a published experiment did, and scores recorded runs per rule so the untested
ones are visible.
"""

import math

CHARS_PER_TOKEN = 4.0
TURNS_PER_RUN = 10.5          # the published experiment averaged 9.3 to 10.5 turns
CACHED_PRICE_FRACTION = 0.1   # cached input tokens usually cost about a tenth


def tokens(text):
    """Rough token count: four characters per token is close enough for a budget."""
    return len(text) / CHARS_PER_TOKEN


def run_cost(file_tokens, turns=TURNS_PER_RUN, price_per_million=3.0,
             cached_fraction=CACHED_PRICE_FRACTION):
    """Cost of carrying the file through one run.

    The first turn pays full price for the file. Every later turn re-sends it, mostly
    from cache, which is why the token growth is larger than the cost growth.
    """
    if turns <= 0:
        return 0.0
    first = file_tokens * price_per_million / 1e6
    later = (turns - 1) * file_tokens * cached_fraction * price_per_million / 1e6
    return first + later


def wilson_lower(successes, n, z=1.96):
    """Lower bound on a pass rate. With few runs, 100% is not 100%."""
    if n <= 0:
        return 0.0
    p = successes / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - margin)


class Rule:
    def __init__(self, text, check=None):
        self.text = text
        self.check = check

    @property
    def verified(self):
        return bool(self.check)


def parse_rules(text):
    """Read rules from a file: bullet lines, with an optional (check: name) suffix."""
    rules = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith(("- ", "* ")):
            continue
        body = line[2:].strip()
        check = None
        if body.endswith(")") and "(check:" in body:
            body, _, tail = body.rpartition("(check:")
            body = body.strip()
            check = tail.rstrip(")").strip()
        rules.append(Rule(body, check))
    return rules


def score(runs, rules):
    """Per-rule pass rate over recorded runs, plus the rules no run can fail."""
    out = []
    for rule in rules:
        if not rule.verified:
            out.append({"rule": rule, "runs": 0, "passes": 0, "rate": None, "lower": None})
            continue
        passes = sum(1 for run in runs if run.get(rule.check, False))
        n = len(runs)
        out.append({"rule": rule, "runs": n, "passes": passes,
                    "rate": passes / n if n else 0.0,
                    "lower": wilson_lower(passes, n)})
    return out


# Word counts and measured results from the published experiment.
MEASURED = [
    ("none", 0, 0.0, 0.0, 0.0, 0.46),
    ("12 lines", 222, 0.043, 0.0031, 0.0, 1.0),
    ("40 lines", 387, 0.044, 0.0034, 0.0, 1.0),
    ("200 lines", 1900, 0.061, 0.0046, 0.0, 1.0),
]


def demo():
    print("What the file costs per run, at 10.5 turns and $3 per million input tokens")
    print("  %-10s %8s %10s %12s" % ("version", "tokens", "per run", "per 1k runs"))
    for name, words, cost_sonnet, cost_haiku, _, _ in MEASURED:
        text = " ".join(["word"] * words)
        t = tokens(text)
        print("  %-10s %8.0f %10.3f %12.2f"
              % (name, t, run_cost(t), run_cost(t) * 1000))
    print("  measured cost per run in the experiment: $0.043 (12 lines) to $0.061 (200 lines)")
    print()

    print("Rule compliance, as measured, and what 36 runs can actually promise")
    for name, _, _, _, _, rate in MEASURED:
        runs = 36 if name == "200 lines" else 12
        lower = wilson_lower(round(rate * runs), runs)
        print("  %-10s %5.0f%% observed, lower bound %.0f%% over %d runs"
              % (name, rate * 100, lower * 100, runs))
    print()

    rules = [
        Rule("Money is invoicely.money.Money in integer cents", "money"),
        Rule("Bad input raises InvalidInput, missing records NotFound", "errors"),
        Rule("Time only from invoicely.clock.now()", "clock"),
        Rule("Ids from invoicely.ids.new_id(prefix)", "ids"),
        Rule("One event per data change, named entity.past_tense", "events"),
        Rule("Read and write only through store.get/find/put", "store"),
        Rule("Records are immutable; build a copy with dataclasses.replace", "immutable"),
        Rule("Rates are integer basis points, 1 to 10000", "rates"),
        Rule("Every public service function is re-exported in __all__", None),
        Rule("Never delete records; set deleted_at on a copy", "soft_delete"),
        Rule("Every mutating function takes actor and calls auth.require", None),
        Rule("Update CHANGELOG.md for every user-visible change", None),
    ]
    # Twelve recorded runs: the 12 checked rules pass, the 3 unchecked ones are unknown.
    runs = [{c: True for c in ("money", "errors", "clock", "ids", "events", "store",
                               "immutable", "rates", "soft_delete")} for _ in range(12)]
    runs[0]["clock"] = False  # one miss, so the bound is not a point

    print("Recorded runs scored per rule (%d runs)" % len(runs))
    unverified = 0
    for row in score(runs, rules):
        if row["rate"] is None:
            unverified += 1
            print("  UNVERIFIED  %-58s %s" % (row["rule"].text[:58], "no check"))
        else:
            print("  %3d/%-3d     %-58s lower bound %.0f%%"
                  % (row["passes"], row["runs"], row["rule"].text[:58], row["lower"] * 100))
    print("  %d of %d rules have no check: the file reads as a spec and behaves as a suggestion"
          % (unverified, len(rules)))
    print()

    print("Where the money goes at 1,000 runs a day")
    for name, words, *_ in MEASURED:
        t = tokens(" ".join(["word"] * words))
        print("  %-10s $%7.2f a day, $%8.2f a month" % (name, run_cost(t) * 1000, run_cost(t) * 30000))


if __name__ == "__main__":
    demo()
