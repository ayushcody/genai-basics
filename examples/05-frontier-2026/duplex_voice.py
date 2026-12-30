"""Who decides when the agent speaks: turn detection against a duplex loop.

Runs offline, standard library only:

    python duplex_voice.py

The pipeline in chapter 11 waits for silence, then answers. A full-duplex model
hears while it talks. This simulates both against the same synthetic
conversation, 20 ms at a time, and counts the three things a listener notices:
how long it waits before answering, how often it talks over the user, and how
much of the user's speech it never hears.
"""

FRAME_MS = 20
WORDS_PER_SECOND = 3.0


class Policy:
    """When to start speaking, and whether anything is heard while speaking."""

    def __init__(self, name, silence_ms, yield_ms=None, half_duplex=True):
        self.name = name
        self.silence_ms = silence_ms
        self.yield_ms = yield_ms
        self.half_duplex = half_duplex


PIPELINE = Policy("pipeline", silence_ms=500, half_duplex=True)
DUPLEX = Policy("duplex", silence_ms=300, yield_ms=200, half_duplex=False)


def frames(segments, frame_ms=FRAME_MS):
    """Turn ('user' | 'silence', duration_ms) segments into one frame per tick."""
    out = []
    t = 0
    for kind, duration in segments:
        for _ in range(int(duration // frame_ms)):
            out.append((t, kind))
            t += frame_ms
    return out


def utterance_bounds(segments, frame_ms=FRAME_MS):
    """Start and end of each user utterance, so we can tell a pause from a finish."""
    starts, ends = [], []
    t = 0
    for kind, duration in segments:
        if kind == "user":
            starts.append(t)
        t += duration
        if kind == "user":
            ends.append(t)
    return starts, ends


def simulate(policy, segments, answer_ms=900, tool_latency_ms=0, filler_ms=0, frame_ms=FRAME_MS):
    """Run one policy over one conversation and count what a listener notices.

    tool_latency_ms is dead air before the model speaks at all; filler_ms is a
    short phrase spoken first so the caller hears something while a tool runs.
    """
    user_starts, ends = utterance_bounds(segments, frame_ms)
    last_user_end = ends[-1] if ends else 0
    silence = 0
    model_until = -1
    pending_start = None
    overlap = 0
    missed_ms = 0
    starts = []
    yields = 0

    for t, kind in frames(segments, frame_ms):
        user = kind == "user"
        silence = 0 if user else silence + frame_ms
        speaking = t < model_until

        if not speaking:
            overlap = 0
            if pending_start is None and silence >= policy.silence_ms:
                pending_start = t + (0 if filler_ms else tool_latency_ms)
            if pending_start is not None and t >= pending_start:
                starts.append((t, t + filler_ms + tool_latency_ms + answer_ms))
                model_until = t + filler_ms + tool_latency_ms + answer_ms
                pending_start = None
        elif user:
            if policy.half_duplex:
                missed_ms += frame_ms
            else:
                overlap += frame_ms
                if policy.yield_ms is not None and overlap >= policy.yield_ms:
                    model_until = t
                    yields += 1
                    overlap = 0
        else:
            overlap = 0

    cutoffs = 0
    talked_over = 0
    for start, stop in starts:
        resumed = [u for u in user_starts if start < u < stop]
        if resumed:
            talked_over += 1
            if policy.half_duplex or policy.yield_ms is None:
                cutoffs += 1  # nothing can stop it: the words are lost

    gap = None
    for start, stop in starts:
        if start >= last_user_end:
            gap = start - last_user_end
            break

    return {
        "policy": policy.name,
        "starts": len(starts),
        "talked_over": talked_over,
        "cutoffs": cutoffs,
        "yields": yields,
        "response_gap_ms": gap,
        "missed_user_ms": missed_ms,
        "words_lost": round(missed_ms / 1000.0 * WORDS_PER_SECOND, 1),
    }


CONVERSATION = [
    ("user", 1200),     # "I need a table"
    ("silence", 800),   # a pause, not the end of the thought
    ("user", 1100),     # "for two, Friday at seven"
    ("silence", 4000),
]


def sweep(segments=CONVERSATION):
    print("Silence threshold against what the caller notices")
    print("%-9s %6s %6s %10s %8s %11s" % ("policy", "thr ms", "starts", "talked over", "yields", "missed ms"))
    for silence_ms in (100, 300, 500, 800, 1200):
        for base in (True, False):
            policy = Policy(
                "pipeline" if base else "duplex",
                silence_ms=silence_ms,
                yield_ms=None if base else 200,
                half_duplex=base,
            )
            r = simulate(policy, segments, answer_ms=1400)
            print(
                "%-9s %6d %6d %10d %8d %11d"
                % (r["policy"], silence_ms, r["starts"], r["talked_over"], r["yields"], r["missed_user_ms"])
            )
    print()


def demo():
    for policy in (PIPELINE, DUPLEX):
        r = simulate(policy, CONVERSATION)
        print(
            "%-9s starts=%d talked_over=%d cutoffs=%d yields=%d gap=%sms missed=%dms (%s words)"
            % (
                r["policy"],
                r["starts"],
                r["talked_over"],
                r["cutoffs"],
                r["yields"],
                r["response_gap_ms"],
                r["missed_user_ms"],
                r["words_lost"],
            )
        )
    print()

    with_tool = simulate(DUPLEX, CONVERSATION, tool_latency_ms=600)
    print("Same duplex loop, but the answer needs a tool call first")
    print("  response gap with the tool: %sms" % with_tool["response_gap_ms"])
    filler = Policy("duplex+filler", silence_ms=300, yield_ms=200, half_duplex=False)
    spoken = simulate(filler, CONVERSATION, answer_ms=900, tool_latency_ms=600, filler_ms=200)
    print("  speaking a filler before the tool: gap=%sms" % spoken["response_gap_ms"])
    print()
    sweep()


if __name__ == "__main__":
    demo()
