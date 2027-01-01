"""Speculative decoding: what a draft buys, and when the batch takes it back.

Runs offline, standard library only:

    python spec_decode.py

A draft model proposes k tokens in one batched pass; the target verifies them in
a single forward pass and keeps the prefix it agrees with, plus one bonus token.
This module prices one decode step against a plain decoder, sweeps draft length
and batch size, and turns a workload's measured acceptance length into an
expected speedup. Every number here is arithmetic on a latency model, not a
benchmark: the point is the shape, and you supply the milliseconds.
"""


class Server:
    """A target model and a draft, priced in milliseconds.

    target_read_ms is the time to stream the target's weights once, which is
    what a batch-1 decode step mostly spends its time on. target_token_ms is
    the per-token math, which only starts to dominate as the batch grows.
    The draft is a small model, so its read is small and its math is cheap.
    """

    def __init__(self, name, target_read_ms, target_token_ms, draft_read_ms,
                 draft_token_ms, k=15, p=0.76):
        self.name = name
        self.target_read_ms = target_read_ms
        self.target_token_ms = target_token_ms
        self.draft_read_ms = draft_read_ms
        self.draft_token_ms = draft_token_ms
        self.k = k
        self.p = p


# Illustrative numbers for a large target and a 400M-parameter draft on one GPU.
BIG = Server(
    "target + draft",
    target_read_ms=40.0,     # stream the target's weights once
    target_token_ms=0.6,     # per-token math, per sequence
    draft_read_ms=0.45,      # a draft 100x smaller reads 100x less
    draft_token_ms=0.08,
    k=15,
    p=0.76,
)


def acceptance_length(p, k):
    """Expected tokens produced per verification step.

    Draft token i survives only if the k tokens before it survived, so its
    chance of being accepted is p**i. The target also contributes one token of
    its own at the first disagreement (or after the last draft), so the step
    yields 1 + p + p**2 + ... + p**k tokens.
    """
    if k <= 0:
        return 1.0
    total = 1.0
    power = 1.0
    for _ in range(k):
        power *= p
        total += power
    return total


def implied_p(accept_length, k):
    """The per-position acceptance probability that produces this length."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if acceptance_length(mid, k) < accept_length:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def forward_ms(read_ms, token_ms, tokens, batch):
    """One forward pass over `tokens` positions for `batch` sequences.

    A pass is either limited by reading the weights or by the math. At batch 1
    the read dominates, which is why checking 16 positions costs about the same
    as checking one. At a large batch the math dominates, and the check stops
    being free.
    """
    return max(read_ms, tokens * batch * token_ms)


def plain_tps(server, batch):
    """Tokens per second, no draft: one token per forward pass."""
    ms = forward_ms(server.target_read_ms, server.target_token_ms, 1, batch)
    return batch * 1000.0 / ms


def spec_tps(server, batch, k=None, p=None):
    """Tokens per second with a draft of length k."""
    k = server.k if k is None else k
    p = server.p if p is None else p
    al = acceptance_length(p, k)
    draft = forward_ms(server.draft_read_ms, server.draft_token_ms, k, batch)
    verify = forward_ms(server.target_read_ms, server.target_token_ms, k + 1, batch)
    return batch * al * 1000.0 / (draft + verify)


def speedup(server, batch, k=None, p=None):
    return spec_tps(server, batch, k, p) / plain_tps(server, batch)


def step_cost_ms(server, batch, k=None):
    """Draft plus verify, in milliseconds, for one speculative step."""
    k = server.k if k is None else k
    draft = forward_ms(server.draft_read_ms, server.draft_token_ms, k, batch)
    verify = forward_ms(server.target_read_ms, server.target_token_ms, k + 1, batch)
    return draft + verify


def break_even_length(server, batch=1, k=None):
    """Acceptance length at which a speculative step ties plain decoding.

    One step costs `step` milliseconds and yields AL tokens; plain decoding
    yields one token per `plain` milliseconds. Tie when AL / step = 1 / plain.
    """
    k = server.k if k is None else k
    plain = forward_ms(server.target_read_ms, server.target_token_ms, 1, batch)
    return step_cost_ms(server, batch, k) / plain


def best_k(server, batch, ks=None):
    """The draft length with the highest throughput at this batch size."""
    ks = ks or range(1, 25)
    return max(((k, speedup(server, batch, k)) for k in ks), key=lambda pair: pair[1])


# Acceptance lengths published for the MiniCPM-o 5.5 DSpark draft, by workload.
DOMAINS = [
    ("HumanEval, code", 8.18),
    ("MathVista", 5.77),
    ("GraphWalks", 5.16),
    ("LongBench, long context", 5.05),
    ("OCRBench", 4.86),
    ("MMMU, multimodal", 4.82),
    ("Arena, chat", 4.18),
    ("LongBench, thinking", 3.70),
]


def demo():
    print("Acceptance length at k = 15, by per-position acceptance probability")
    for p in (0.5, 0.6, 0.7, 0.76, 0.8, 0.9):
        print("  p=%.2f  acceptance length %.2f  break-even length %.2f"
              % (p, acceptance_length(p, 15), break_even_length(BIG, 1, 15)))
    print()

    print("Speedup at batch 1, from a measured acceptance length")
    for name, al in DOMAINS:
        p = implied_p(al, 15)
        print("  %-26s AL %5.2f  implied p %.2f  speedup %.2fx"
              % (name, al, p, speedup(BIG, 1, 15, p)))
    print()

    print("Draft length sweep: throughput against plain decoding")
    print("  %-6s %10s %10s %10s" % ("k", "batch 1", "batch 8", "batch 64"))
    for k in (1, 2, 4, 8, 15, 20):
        print("  %-6d %9.2fx %9.2fx %9.2fx"
              % (k, speedup(BIG, 1, k), speedup(BIG, 8, k), speedup(BIG, 64, k)))
    print()

    print("Batch sweep at k = 15, p = 0.76")
    for batch in (1, 2, 4, 8, 16, 32, 64, 128):
        print("  batch %4d  spec %8.1f tok/s  plain %8.1f tok/s  speedup %5.2fx"
              % (batch, spec_tps(BIG, batch), plain_tps(BIG, batch), speedup(BIG, batch)))
    print()

    print("Best draft length by batch size")
    for batch in (1, 2, 4, 8, 16, 32, 64):
        k, gain = best_k(BIG, batch)
        verdict = "draft off" if gain < 1.0 else "k=%d" % k
        print("  batch %3d  best %-9s speedup %.2fx" % (batch, verdict, gain))
    print()

    print("What the draft's own size does to break-even, at k = 15, p = 0.76")
    for name, read_ms in (("100x smaller", 0.45), ("10x smaller", 4.0), ("same size", 40.0)):
        draft = Server(name, BIG.target_read_ms, BIG.target_token_ms,
                       draft_read_ms=read_ms, draft_token_ms=0.08, k=15, p=0.76)
        print("  draft %-12s break-even AL %5.2f  chat speedup %.2fx"
              % (name, break_even_length(draft, 1, 15), speedup(draft, 1, 15, 0.76)))


if __name__ == "__main__":
    demo()
