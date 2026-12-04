"""Voice agent latency budget and end-of-turn detection. (Chapter 11)

Shows two ideas with no dependencies and no API key:
1. A latency budget: the delay a caller feels is the sum of several stages.
2. A silence-based end-of-turn detector over per-frame energy values.

The numbers in the example are made up for illustration. Replace them with
timings you measure from your own pipeline.
"""


def latency_budget(stages):
    """Return (total_ms, slowest_stage_name) for a dict of stage -> milliseconds."""
    if not stages:
        raise ValueError("no stages given")
    total = sum(stages.values())
    slowest = max(stages, key=stages.get)
    return total, slowest


def end_of_turn(frame_energies, frame_ms=20, speech_threshold=0.1, silence_ms=600):
    """Return the index of the frame where the caller's turn ends, or None.

    A turn ends once speech has been heard and then silence lasts at least
    silence_ms. Energy at or above speech_threshold counts as speech.
    """
    needed = max(1, silence_ms // frame_ms)
    heard_speech = False
    quiet = 0
    for i, energy in enumerate(frame_energies):
        if energy >= speech_threshold:
            heard_speech = True
            quiet = 0
        elif heard_speech:
            quiet += 1
            if quiet >= needed:
                return i
    return None


if __name__ == "__main__":
    stages = {
        "end-of-turn wait": 600,
        "STT final chunk": 150,
        "LLM first tokens": 400,
        "TTS first audio": 200,
        "network": 100,
    }
    total, slowest = latency_budget(stages)
    print(f"Caller waits about {total} ms. Slowest stage: {slowest}.")

    # 10 frames of speech, then silence.
    frames = [0.5] * 10 + [0.02] * 40
    for silence_ms in (200, 600, 1000):
        idx = end_of_turn(frames, silence_ms=silence_ms)
        print(f"silence {silence_ms} ms -> turn ends at frame {idx}")
