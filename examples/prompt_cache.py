"""Prompt caching and batching arithmetic. Runs offline, no dependencies.

    python prompt_cache.py

Prices are multipliers on the base input price, which is why nothing here needs
a live price list: check your provider's page for the current multipliers.
"""

BASE_PRICE_PER_MTOK = 3.00  # dollars per million input tokens, for the worked example
WRITE_5M = 1.25             # cache write, short TTL
WRITE_1H = 2.00             # cache write, long TTL
READ = 0.10                 # cache read
MIN_CACHE_TOKENS = 1024     # below this a prefix is never cached
BATCH_DISCOUNT = 0.50       # batch rates are half of standard
BATCH_MIN_REQUESTS = 200    # below this the engineering time costs more than the discount
BATCH_MIN_DEADLINE_HOURS = 2.0  # a batch may take an hour; leave room to poll and retry


def reusable_prefix(blocks):
    """Tokens that can be reused: everything before the first volatile block."""
    total = 0
    for block in blocks:
        if not block.get("stable", False):
            break
        total += block["tokens"]
    return total


def layout(blocks):
    """Stable blocks first, volatile last, with one cache breakpoint.

    Each block is {"key": str, "tokens": int, "stable": bool, "text": str}.
    Returns {"blocks": ordered, "breakpoint": index or None, "cacheable_tokens": n}.
    """
    stable = [b for b in blocks if b.get("stable", False)]
    volatile = [b for b in blocks if not b.get("stable", False)]
    ordered = stable + volatile
    cacheable = sum(b["tokens"] for b in stable)
    breakpoint = len(stable) - 1 if stable and cacheable >= MIN_CACHE_TOKENS else None
    return {"blocks": ordered, "breakpoint": breakpoint, "cacheable_tokens": cacheable}


def mark_cache_control(ordered, breakpoint, ttl="5m"):
    """Put cache_control on the breakpoint block only, the way the API wants it."""
    marked = []
    for index, block in enumerate(ordered):
        block = dict(block)
        if index == breakpoint:
            block["cache_control"] = {"type": "ephemeral", "ttl": ttl}
        marked.append(block)
    return marked


def break_even_hit_rate(write, read, requests):
    """Share of later requests that must hit for caching to beat not caching."""
    if requests < 2:
        return 1.0
    rate = (write - 1) / ((requests - 1) * (1 - read))
    return min(1.0, max(0.0, rate))


def cost_model(prefix_tokens, requests, base_price=BASE_PRICE_PER_MTOK,
               write=WRITE_5M, read=READ, hits=None):
    """Price one prefix sent `requests` times, with and without caching.

    `hits` is how many of the later requests hit the cache. Default: all of them.
    """
    hits = requests - 1 if hits is None else hits
    hits = max(0, min(hits, requests - 1))
    per_token = base_price / 1_000_000
    no_cache = requests * prefix_tokens * per_token
    cached = (write + hits * read + (requests - 1 - hits)) * prefix_tokens * per_token
    return {
        "requests": requests,
        "hits": hits,
        "no_cache": round(no_cache, 6),
        "cached": round(cached, 6),
        "saving": round(no_cache - cached, 6),
        "saving_pct": round(100 * (no_cache - cached) / no_cache, 1),
        "break_even_hit_rate": round(break_even_hit_rate(write, read, requests), 4),
    }


def choose_route(requests, deadline_hours, base_price=BASE_PRICE_PER_MTOK,
                 min_requests=BATCH_MIN_REQUESTS,
                 min_deadline_hours=BATCH_MIN_DEADLINE_HOURS):
    """Synchronous or batch, from volume and how long the answer can wait."""
    if requests < min_requests:
        return {"route": "sync", "why": "under %d requests: the discount is smaller "
                "than the cost of a second code path" % min_requests}
    if deadline_hours < min_deadline_hours:
        return {"route": "sync", "why": "deadline under %.0f hours: a batch can take an "
                "hour and the result is not guaranteed" % min_deadline_hours}
    return {"route": "batch", "why": "%d requests and %.0f hours to spare: batch rates are "
            "%.0f percent off" % (requests, deadline_hours, 100 * BATCH_DISCOUNT),
            "batch_price": base_price * (1 - BATCH_DISCOUNT)}


BLOCKS = [
    {"key": "requested_at", "tokens": 20, "stable": False,
     "text": "Request time: 2026-12-15T22:40+05:30"},
    {"key": "instructions", "tokens": 640, "stable": True,
     "text": "You are a support triage agent. Answer only from the policy."},
    {"key": "tools", "tokens": 900, "stable": True,
     "text": "search_docs(query), lookup_order(order_id)"},
    {"key": "policy", "tokens": 18000, "stable": True, "text": "<policy document>"},
    {"key": "question", "tokens": 60, "stable": False,
     "text": "Can I refund order A-1042?"},
]


if __name__ == "__main__":
    print("before:", [b["key"] for b in BLOCKS])
    print("reusable prefix before:", reusable_prefix(BLOCKS), "tokens")
    laid_out = layout(BLOCKS)
    print("after: ", [b["key"] for b in laid_out["blocks"]])
    print("reusable prefix after: ", reusable_prefix(laid_out["blocks"]), "tokens")
    print("breakpoint at block", laid_out["breakpoint"],
          "->", laid_out["blocks"][laid_out["breakpoint"]]["key"])
    marked = mark_cache_control(laid_out["blocks"], laid_out["breakpoint"])
    print("cache_control on:", [b["key"] for b in marked if "cache_control" in b])
    print()

    print("20,000-token prefix, 10 requests, $3/MTok, all hits:")
    print(" ", cost_model(20000, 10))
    print("same, but only 3 of 9 later requests hit:")
    print(" ", cost_model(20000, 10, hits=3))
    print("1-hour TTL (2x write), 10 requests, all hits:")
    print(" ", cost_model(20000, 10, write=WRITE_1H))
    print()

    for requests, hours in ((2000, 6), (50, 6), (2000, 0.5)):
        print("%4d requests, %3.1f h ->" % (requests, hours), choose_route(requests, hours))
