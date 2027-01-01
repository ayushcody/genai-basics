"""What a training run costs: FLOPs, MFU, chip-hours and the bill.

Runs offline, standard library only:

    python training_budget.py

Four numbers turn a model announcement into a budget: active parameters, tokens,
model FLOPs utilization, and a price per GPU-hour. This module computes them,
checks a published run against its own arithmetic, and answers the questions you
actually ask before a run: what does it cost, how long does it take, and what
utilization would this budget require.
"""

SECONDS_PER_HOUR = 3600.0
FLOP_PER_PARAM_TOKEN = 6.0  # 2 in the forward pass, 4 in the backward pass


class Run:
    """A pretraining configuration and the hardware it runs on."""

    def __init__(self, name, active_params, total_params, tokens, mfu,
                 peak_flops_per_gpu, price_per_gpu_hour, gpus):
        self.name = name
        self.active_params = active_params
        self.total_params = total_params
        self.tokens = tokens
        self.mfu = mfu
        self.peak_flops_per_gpu = peak_flops_per_gpu
        self.price_per_gpu_hour = price_per_gpu_hour
        self.gpus = gpus


def flops(run):
    """6 * active parameters * tokens.

    Active, not total: a mixture-of-experts model routes each token to a subset
    of its experts, so the parameters that do arithmetic for that token are the
    ones that count. Total parameters decide whether the model fits in memory.
    """
    return FLOP_PER_PARAM_TOKEN * run.active_params * run.tokens


def sustained_flops_per_gpu(run):
    return run.peak_flops_per_gpu * run.mfu


def gpu_hours(run, mfu=None):
    mfu = run.mfu if mfu is None else mfu
    if mfu <= 0:
        raise ValueError("MFU must be positive")
    return flops(run) / (run.peak_flops_per_gpu * mfu * SECONDS_PER_HOUR)


def wall_days(run, mfu=None):
    return gpu_hours(run, mfu) / run.gpus / 24.0


def cost(run, mfu=None):
    return gpu_hours(run, mfu) * run.price_per_gpu_hour


def cost_per_million_tokens(run, mfu=None):
    return cost(run, mfu) / (run.tokens / 1e6)


def tokens_per_param(run):
    return run.tokens / run.active_params


def mfu_for_budget(run, budget):
    """The utilization a fixed budget buys, at this price per GPU-hour."""
    hours = budget / run.price_per_gpu_hour
    return flops(run) / (run.peak_flops_per_gpu * hours * SECONDS_PER_HOUR)


def implied_mfu_from_hours(run, billed_hours):
    """The utilization a published GPU-hour count implies, for the whole bill."""
    return flops(run) / (run.peak_flops_per_gpu * billed_hours * SECONDS_PER_HOUR)


# River-1-Base, as published on 31 December 2026.
RIVER = Run(
    "River-1-Base",
    active_params=52.8e9,
    total_params=2.66e12,
    tokens=15.42e12,
    mfu=0.573,
    peak_flops_per_gpu=2.5e15,
    price_per_gpu_hour=5.45,
    gpus=2304,
)
RIVER_BILLED_GPU_HOURS = 1.38e6
RIVER_PUBLISHED_COST = 7.5e6


def demo():
    print("River-1-Base: 6 x active x tokens")
    print("  FLOPs              %.2e" % flops(RIVER))
    print("  tokens per param   %.0f" % tokens_per_param(RIVER))
    print()

    print("The ideal bill at the headline MFU, then the published bill")
    print("  MFU (16K stage)    %.1f%%" % (RIVER.mfu * 100))
    print("  GPU-hours, ideal   %s" % "{:,.0f}".format(gpu_hours(RIVER)))
    print("  GPU-hours, billed  %s" % "{:,.0f}".format(RIVER_BILLED_GPU_HOURS))
    print("  cost, ideal        $%s" % "{:,.0f}".format(cost(RIVER)))
    print("  cost, billed       $%s" % "{:,.0f}".format(RIVER_PUBLISHED_COST))
    print("  implied MFU across the whole bill  %.1f%%"
          % (implied_mfu_from_hours(RIVER, RIVER_BILLED_GPU_HOURS) * 100))
    print("  full-fleet wall clock at the ideal %s GPU-hours: %.0f days"
          % ("{:,.0f}".format(gpu_hours(RIVER)), gpu_hours(RIVER) / RIVER.gpus / 24.0))
    print()

    print("What the bill says about the price of a token")
    print("  cost per million training tokens, billed  $%.2f"
          % (RIVER_PUBLISHED_COST / (RIVER.tokens / 1e6)))
    print("  serving price, per million tokens         $1.00 in / $5.00 out")
    print("  ratio: one million tokens read costs %.0f%% of one million tokens written"
          % (100.0 * (RIVER_PUBLISHED_COST / (RIVER.tokens / 1e6)) / 5.0))
    print()

    print("Tokens per parameter, and what the ratio costs")
    for name, tpp in (("Chinchilla (2022)", 20.0), ("River-0-Base", 278.0),
                      ("River-1-Base", 292.0), ("Kimi K3.1 Pro, est.", 500.0)):
        print("  %-20s %6.0f tokens per parameter" % (name, tpp))
    print("  at 20 tokens per parameter River-1-Base would train on %.1fT tokens,"
          % (20.0 * RIVER.active_params / 1e12))
    print("  a %.1fx smaller run by FLOPs" % (RIVER.tokens / (20.0 * RIVER.active_params)))
    print()

    print("A dense model with the same active parameters costs the same FLOPs")
    dense = Run("dense 52.8B", 52.8e9, 52.8e9, RIVER.tokens, RIVER.mfu,
                RIVER.peak_flops_per_gpu, RIVER.price_per_gpu_hour, RIVER.gpus)
    print("  dense 52.8B   FLOPs %.2e   ideal cost $%s"
          % (flops(dense), "{:,.0f}".format(cost(dense))))
    print("  River-1-Base  FLOPs %.2e   ideal cost $%s"
          % (flops(RIVER), "{:,.0f}".format(cost(RIVER))))
    print("  the 2.66T total is capacity the training FLOPs do not charge for,")
    print("  and serving charges for it in memory, not in arithmetic (chapter 18)")
    print()

    print("Budget first: what utilization does each budget demand?")
    for budget in (1e6, 5e6, 7.5e6, 2e7):
        needed = mfu_for_budget(RIVER, budget)
        verdict = "possible" if needed <= 1.0 else "impossible at any utilization"
        print("  $%-9s needs MFU %6.1f%%  %s"
              % ("{:,.0f}".format(budget), needed * 100, verdict))
    print()

    print("The same run on 8 GPUs, and on 2,304")
    for gpus in (8, 64, 2304):
        r = Run("x", RIVER.active_params, RIVER.total_params, RIVER.tokens, RIVER.mfu,
                RIVER.peak_flops_per_gpu, RIVER.price_per_gpu_hour, gpus)
        print("  %5d GPUs  %8.1f days  $%s" % (gpus, wall_days(r), "{:,.0f}".format(cost(r))))


if __name__ == "__main__":
    demo()
