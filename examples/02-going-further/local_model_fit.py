"""Will a model fit? Weights plus KV cache, before you download it. (Chapter 18)

Shows: the two numbers that decide whether an open-weight model fits on a card,
and why concurrency multiplies the second one.

This is a floor, not a measurement. It ignores fragmentation, the compute
buffers, the runtime's own reservations and anything else the machine is
doing. Treat the total as a number you want to be comfortably under.

Run:
    python local_model_fit.py
"""

GIB = 1024 ** 3
OVERHEAD_GIB = 0.5  # a rough allowance for buffers and fragmentation


def kv_cache_gib(layers, kv_heads, head_dim, context, bytes_per_element=2, slots=1):
    """KV cache for `slots` sequences of `context` tokens each.

    2 bytes per element is a 16-bit cache; pass 1 for q8_0, which halves it.
    """
    per_token = 2 * layers * kv_heads * head_dim * bytes_per_element  # 2: keys and values
    return per_token * context * slots / GIB


def plan(weight_gib, layers, kv_heads, head_dim, context,
         bytes_per_element=2, slots=1, overhead_gib=OVERHEAD_GIB):
    kv_gib = kv_cache_gib(layers, kv_heads, head_dim, context, bytes_per_element, slots)
    total = weight_gib + kv_gib + overhead_gib
    return {
        "weights_gib": round(weight_gib, 2),
        "kv_gib": round(kv_gib, 2),
        "overhead_gib": overhead_gib,
        "total_gib": round(total, 2),
        "slots": slots,
        "cache_bits": 8 if bytes_per_element == 1 else bytes_per_element * 8,
    }


CARDS = [("8 GB", 8), ("12 GB", 12), ("16 GB", 16), ("24 GB", 24), ("48 GB", 48)]


def smallest_card_that_fits(total_gib):
    for label, size in CARDS:
        if total_gib <= size:
            return label
    return "none of these; needs more than 48 GB"


def report(name, weight_gib, layers, kv_heads, head_dim, context):
    print(f"\n{name}")
    print(f"  weights {weight_gib} GiB, {layers} layers, {kv_heads} KV heads, "
          f"head dim {head_dim}, {context} tokens of context")
    print(f"  {'users':>5}  {'cache':>7}  {'bits':>4}  {'total':>7}  smallest card")
    for slots, bytes_per_element in ((1, 2), (4, 2), (4, 1)):
        p = plan(weight_gib, layers, kv_heads, head_dim, context,
                 bytes_per_element=bytes_per_element, slots=slots)
        print(f"  {slots:>5}  {p['kv_gib']:>6}G  {p['cache_bits']:>4}  "
              f"{p['total_gib']:>6}G  {smallest_card_that_fits(p['total_gib'])}")
    print("  The 8-bit cache row is the same users for less memory: "
          "a quantized KV cache is the usual first lever.")


if __name__ == "__main__":
    # The worked example from the chapter: a published 8-billion-parameter
    # model config, with the Q4_K_M weights file as published.
    report(
        "8B model, Q4_K_M weights (4.68 GiB file)",
        weight_gib=4.68,
        layers=36,
        kv_heads=8,
        head_dim=128,
        context=40960,
    )
    print("\nThe download is 4.68 GiB; one user at full context needs about 10.8 GiB.")
    print("Size the machine from the second number, never the first.")
