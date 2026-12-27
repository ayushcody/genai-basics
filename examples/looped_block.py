"""Looped models: depth bought with compute instead of parameters.

Runs offline, standard library only:

    python looped_block.py

A looped model stores one copy of a block of layers and runs it more than once.
GLM-5.4 stores 78 decoder layers and executes 106: 26 prelude, then 28 layers
twice, then 24 coda. This does the arithmetic that matters when you are
choosing a model: stored parameters, compute per token, and KV bytes for a
context, for a looped layout and for a stacked model with the same depth.
"""

from dataclasses import dataclass


@dataclass
class Layout:
    name: str
    prelude: int
    loop_layers: int
    cycles: int
    coda: int
    params_per_layer: float      # in billions, active parameters per layer
    kv_bytes_per_layer: float    # per token, full attention
    window_tokens: int = 0       # 0 means the later cycles keep full KV

    def stored_layers(self):
        return self.prelude + self.loop_layers + self.coda

    def executed_layers(self):
        return self.prelude + self.loop_layers * self.cycles + self.coda

    def parameters(self):
        """Billions. Looping reuses weights, so only stored layers count."""
        return self.stored_layers() * self.params_per_layer

    def flops_per_token(self):
        """Rough dense approximation: 2 * parameters touched per token."""
        return 2 * self.executed_layers() * self.params_per_layer * 1e9

    def kv_bytes(self, context_tokens):
        """KV for one sequence. Later cycles reuse the first pass's selection."""
        first = self.prelude + self.loop_layers + self.coda
        total = first * context_tokens * self.kv_bytes_per_layer
        if self.cycles > 1:
            own = self.window_tokens or context_tokens
            total += (self.cycles - 1) * self.loop_layers * min(context_tokens, own) * self.kv_bytes_per_layer
        return total

    def summary(self, context_tokens=32768):
        return {
            "model": self.name,
            "stored_layers": self.stored_layers(),
            "executed_layers": self.executed_layers(),
            "parameters_b": round(self.parameters(), 1),
            "gflops_per_token": round(self.flops_per_token() / 1e9, 1),
            "kv_gb_at_context": round(self.kv_bytes(context_tokens) / 1e9, 2),
        }


# GLM-5.4's shape: 78 stored, 106 executed, about 32B active parameters.
# 32B spread over 78 stored layers is about 0.41B per layer; 106 layers of the
# same width in a stacked model would be a bigger model, which is the point.
# KV per token per layer is small here because the model uses MLA: the cache
# keeps a 512 dimension latent plus a 64 dimension rope key, in two byte
# precision, which is about 1.2 KB per token per layer instead of the tens of
# KB a full multi-head cache would need.
KV_PER_TOKEN_LAYER = 1152.0

LOOPED = Layout("looped (78 stored, 2 cycles)", prelude=26, loop_layers=28, cycles=2,
                coda=24, params_per_layer=0.41, kv_bytes_per_layer=KV_PER_TOKEN_LAYER,
                window_tokens=128)

STACKED = Layout("stacked (106 stored, 1 cycle)", prelude=26, loop_layers=56, cycles=1,
                 coda=24, params_per_layer=0.41, kv_bytes_per_layer=KV_PER_TOKEN_LAYER)

STACKED_SAME_SIZE = Layout("stacked, same 78 layers", prelude=26, loop_layers=28, cycles=1,
                           coda=24, params_per_layer=0.41, kv_bytes_per_layer=KV_PER_TOKEN_LAYER)


def main():
    rows = [m.summary() for m in (LOOPED, STACKED, STACKED_SAME_SIZE)]
    print(f"{'model':<32}{'stored':>7}{'exec':>6}{'params B':>10}{'GFLOP/token':>13}{'KV GB':>8}")
    for r in rows:
        print(f"{r['model']:<32}{r['stored_layers']:>7}{r['executed_layers']:>6}"
              f"{r['parameters_b']:>10}{r['gflops_per_token']:>13}{r['kv_gb_at_context']:>8}")

    print("\nwhat the loop buys and what it costs, against the stacked model of the same depth")
    print(f"  parameters:  {LOOPED.parameters():.1f}B vs {STACKED.parameters():.1f}B "
          f"({STACKED.parameters() / LOOPED.parameters():.2f}x more to store)")
    print(f"  compute:     {LOOPED.flops_per_token() / 1e9:.1f} vs {STACKED.flops_per_token() / 1e9:.1f} GFLOP per token, identical at equal depth")
    print(f"  KV at 32k:   {LOOPED.kv_bytes(32768) / 1e9:.2f} GB vs {STACKED.kv_bytes(32768) / 1e9:.2f} GB")

    print("\nand against itself with one cycle, which is the model without the loop")
    print(f"  compute:     {LOOPED.flops_per_token() / 1e9:.1f} vs {STACKED_SAME_SIZE.flops_per_token() / 1e9:.1f} GFLOP per token "
          f"({LOOPED.flops_per_token() / STACKED_SAME_SIZE.flops_per_token():.2f}x more work per token)")
    print(f"  parameters:  identical at {LOOPED.parameters():.1f}B, because the weights are shared")

    print("\nthree cycles instead of two, same weights")
    three = Layout("looped, 3 cycles", LOOPED.prelude, LOOPED.loop_layers, 3, LOOPED.coda,
                   LOOPED.params_per_layer, LOOPED.kv_bytes_per_layer, LOOPED.window_tokens)
    print(f"  executed layers {three.executed_layers()}, parameters {three.parameters():.1f}B, "
          f"{three.flops_per_token() / 1e9:.1f} GFLOP per token, "
          f"KV at 32k {three.kv_bytes(32768) / 1e6:.0f} MB against {LOOPED.kv_bytes(32768) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
