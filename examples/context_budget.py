"""Context budgeting, compaction and memory for long agent runs (chapter 19).

Runs offline: no API key, no network, so the numbers repeat exactly. The
summariser is a rule-based stand-in for a model call. In a real system you
replace summarize() with a prompt over the same messages and keep the budget,
the clearing and the memory file as they are.

    python context_budget.py
"""

CHARS_PER_TOKEN = 4  # rough English estimate: about four characters per token
MESSAGE_OVERHEAD = 4  # role and framing tokens every chat message carries
MARKERS = ("DECISION:", "CONSTRAINT:", "OPEN:", "TODO:", "ID:")


def estimate_tokens(text):
    return max(1, (len(text) + CHARS_PER_TOKEN - 1) // CHARS_PER_TOKEN)


def message_tokens(message):
    return estimate_tokens(message.get("content", "")) + MESSAGE_OVERHEAD


def budget_report(messages, window=8000, reserve_output=1000):
    """Where the window goes, and whether it still fits with room to answer."""
    by_role = {}
    for m in messages:
        by_role[m["role"]] = by_role.get(m["role"], 0) + message_tokens(m)
    used = sum(by_role.values())
    usable = window - reserve_output
    return {
        "window": window,
        "reserve_output": reserve_output,
        "used": used,
        "usable": usable,
        "free": usable - used,
        "over": used > usable,
        "by_role": by_role,
    }


def clear_tool_results(messages, keep_last=2, placeholder="[cleared: result of {name}; call the tool again if you need it]"):
    """Drop old tool output, keep the record that the call happened.

    This is the cheapest lever: file contents and API responses are usually
    re-fetchable, and the model rarely needs the raw payload again.
    """
    tool_indexes = [i for i, m in enumerate(messages) if m["role"] == "tool"]
    keep = set(tool_indexes[-keep_last:]) if keep_last else set()
    out = []
    for i, m in enumerate(messages):
        m = dict(m)
        if m["role"] == "tool" and i not in keep and not m.get("cleared"):
            m["content"] = placeholder.format(name=m.get("name", "a tool"))
            m["cleared"] = True
        out.append(m)
    return out


def summarize(messages):
    """Stand-in for a model-written summary: keep what carries state.

    A real compaction prompt keeps decisions, constraints, open questions,
    identifiers and what has been tried. It loses the prose on purpose.
    """
    lines = []
    for m in messages:
        for line in m.get("content", "").splitlines():
            line = line.strip()
            if m["role"] == "system":
                keep = True
            else:
                keep = any(marker in line for marker in MARKERS)
            if keep and line not in lines:
                lines.append(line)
    names = []
    for m in messages:
        if m["role"] == "tool" and m.get("name") and m["name"] not in names:
            names.append(m["name"])
    parts = []
    if lines:
        parts.append("\n".join(lines))
    if names:
        parts.append("tools used: " + ", ".join(names))
    return "\n".join(parts) if parts else "(nothing worth keeping)"


def compact(messages, keep_recent=4, summarizer=summarize):
    """Fold everything older than the last few messages into one summary."""
    if len(messages) <= keep_recent:
        return [dict(m) for m in messages]
    old, recent = messages[:-keep_recent], messages[-keep_recent:]
    summary = {
        "role": "system",
        "content": "Summary of the steps before this point (lossy by design):\n" + summarizer(old),
        "compacted": True,
    }
    return [summary] + [dict(m) for m in recent]


class Memory:
    """Notes kept outside the window and read back after a reset."""

    def __init__(self):
        self.entries = []

    def add(self, kind, text):
        self.entries.append({"kind": kind, "text": text})

    def render(self, kinds=None, limit=None):
        rows = [e for e in self.entries if kinds is None or e["kind"] in kinds]
        if limit:
            rows = rows[-limit:]
        return "\n".join("- (%s) %s" % (e["kind"], e["text"]) for e in rows)


def sample_transcript():
    """A long run: six tool calls, each dragging a page of text into the window."""
    messages = [
        {"role": "system", "content": "You are a research assistant. CONSTRAINT: never invent a citation."},
        {"role": "user", "content": "Compare our two refund policies and draft a summary. DECISION: cite both documents."},
    ]
    for i in range(6):
        messages.append({"role": "assistant", "content": "Calling search for topic %d. OPEN: whether policy B covers add-ons." % i})
        messages.append({"role": "tool", "name": "search", "content": "result %d: " % i + ("long document text " * 120)})
    messages.append({"role": "assistant", "content": "TODO: verify the add-on clause. ID: doc-42"})
    return messages


def show(label, messages):
    r = budget_report(messages)
    print("%-28s used %5d of %5d usable (%s)" % (
        label, r["used"], r["usable"], "OVER" if r["over"] else "%d free" % r["free"]))
    print("%-28s %s" % ("", ", ".join("%s %d" % (k, v) for k, v in sorted(r["by_role"].items()))))


def demo():
    messages = sample_transcript()
    show("start", messages)
    cleared = clear_tool_results(messages, keep_last=1)
    show("after clearing tool results", cleared)
    compacted = compact(cleared, keep_recent=4)
    show("after compaction", compacted)
    print()
    print("Summary the agent keeps:")
    print(compacted[0]["content"])
    print()
    memory = Memory()
    memory.add("decision", "cite both refund documents")
    memory.add("open", "whether policy B covers add-ons")
    memory.add("id", "doc-42 is the add-on clause")
    print("Memory file, read back after a reset:")
    print(memory.render())
    survived = any("CONSTRAINT" in m["content"] for m in compacted)
    print()
    print("Constraint survived compaction:", survived)


if __name__ == "__main__":
    demo()
