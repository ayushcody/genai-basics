"""Trace one agent run as a span tree, in the OpenTelemetry GenAI shape.

The run is scripted and the tools are fake, so this works offline with no key:
three model calls, two tools, one failing tool call, one retry.

    python trace_run.py          # the tree, then a reading of it
    python trace_run.py --json   # the same spans as OTLP-style JSON
"""

import itertools
import json
import sys

# --- a small span recorder, no dependencies ------------------------------


class Span:
    def __init__(self, recorder, name, parent, kind, attributes, latency_ms=0):
        self.recorder = recorder
        self.latency_ms = latency_ms
        self.name = name
        self.kind = kind
        self.parent_id = parent.span_id if parent else None
        self.span_id = "%016x" % next(recorder.ids)
        self.attributes = dict(attributes)
        self.events = []
        self.status = "STATUS_CODE_UNSET"
        self.start_ms = recorder.now
        self.end_ms = None
        recorder.spans.append(self)

    def set(self, **attributes):
        self.attributes.update(attributes)
        return self

    def error(self, error_type, message=None):
        self.status = "STATUS_CODE_ERROR"
        self.attributes["error.type"] = error_type
        self.events.append({"name": "exception", "attributes": {"error.type": error_type}})
        if message:
            self.events[-1]["attributes"]["error.message"] = message
        return self

    def end(self):
        if self.end_ms is None:
            self.recorder.now += self.latency_ms + 1  # a child always ends before its parent
            self.end_ms = self.recorder.now
        return self

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            self.error(exc_type.__name__, str(exc))
        self.end()
        return False

    @property
    def duration_ms(self):
        return (self.end_ms or self.start_ms) - self.start_ms

    def usage(self):
        return {
            "in": self.attributes.get("gen_ai.usage.input_tokens", 0),
            "out": self.attributes.get("gen_ai.usage.output_tokens", 0),
        }


class Recorder:
    """Collects spans for one trace and exports them in the OTLP JSON shape."""

    def __init__(self, trace_id="4bf92f3577b34da6a3ce929d0e0e4736"):
        self.trace_id = trace_id
        self.spans = []
        self.ids = itertools.count(0x1000)
        self.now = 1_767_000_000_000  # deterministic clock, milliseconds

    def span(self, name, parent=None, kind="INTERNAL", latency_ms=0, **attributes):
        return Span(self, name, parent, kind, attributes, latency_ms)

    # -- views ----------------------------------------------------------

    def tree(self):
        nodes = {}
        for span in self.spans:
            nodes[span.span_id] = {
                "name": span.name,
                "span_id": span.span_id,
                "parent_span_id": span.parent_id,
                "kind": span.kind,
                "status": span.status,
                "duration_ms": span.duration_ms,
                "attributes": span.attributes,
                "children": [],
            }
        roots = []
        for span in self.spans:
            node = nodes[span.span_id]
            if span.parent_id:
                nodes[span.parent_id]["children"].append(node)
            else:
                roots.append(node)
        return roots[0] if len(roots) == 1 else roots

    def to_otlp(self):
        return {
            "resourceSpans": [{
                "resource": {"attributes": [
                    {"key": "service.name", "value": {"stringValue": "genai-basics-demo"}}]},
                "scopeSpans": [{
                    "scope": {"name": "trace_run", "version": "1.0"},
                    "spans": [{
                        "traceId": self.trace_id,
                        "spanId": s.span_id,
                        "parentSpanId": s.parent_id or "",
                        "name": s.name,
                        "kind": s.kind,
                        "startTimeUnixNano": str(s.start_ms * 1_000_000),
                        "endTimeUnixNano": str(s.end_ms * 1_000_000),
                        "attributes": [{"key": k, "value": any_value(v)}
                                       for k, v in s.attributes.items()],
                        "events": [{"name": e["name"], "attributes": [
                            {"key": k, "value": any_value(v)}
                            for k, v in e["attributes"].items()]} for e in s.events],
                        "status": {"code": s.status},
                    } for s in self.spans],
                }],
            }]
        }


def any_value(value):
    if isinstance(value, bool):
        return {"boolValue": value}
    if isinstance(value, int):
        return {"intValue": value}
    if isinstance(value, float):
        return {"doubleValue": value}
    return {"stringValue": str(value)}


# --- reading a trace ----------------------------------------------------


def walk(node):
    yield node
    for child in node.get("children", []):
        yield from walk(child)


def failures(tree):
    """Every failed span with the names of its ancestors, outermost first."""
    found = []

    def visit(node, path):
        path = path + [node["name"]]
        if node["status"] == "STATUS_CODE_ERROR":
            found.append({"path": path, "span": node,
                          "error.type": node["attributes"].get("error.type")})
        for child in node.get("children", []):
            visit(child, path)

    visit(tree, [])
    return found


def check_token_rollup(tree):
    """A span that carries usage may also aggregate its children, never double count.

    Rule: if a span reports tokens and any child reports tokens, the parent must
    equal the sum of those children. A model-call span with tool children is
    fine, because the tools report none.
    """
    problems = []

    def visit(node):
        own = node["attributes"].get("gen_ai.usage.input_tokens")
        kids = [c for c in node.get("children", [])
                if "gen_ai.usage.input_tokens" in c["attributes"]]
        if own is not None and kids:
            total_in = sum(c["attributes"]["gen_ai.usage.input_tokens"] for c in kids)
            total_out = sum(c["attributes"].get("gen_ai.usage.output_tokens", 0) for c in kids)
            if own != total_in or node["attributes"].get("gen_ai.usage.output_tokens") != total_out:
                problems.append((node["name"], own, total_in))
        for child in node.get("children", []):
            visit(child)

    visit(tree)
    return problems


def run_tokens(tree):
    """Tokens for the run, counted once: sum spans whose children report none."""
    total_in = total_out = 0
    for node in walk(tree):
        kids = [c for c in node.get("children", [])
                if "gen_ai.usage.input_tokens" in c["attributes"]]
        if kids:
            continue  # this span aggregates its children, so it is not counted here
        total_in += node["attributes"].get("gen_ai.usage.input_tokens", 0)
        total_out += node["attributes"].get("gen_ai.usage.output_tokens", 0)
    return {"input": total_in, "output": total_out}


def critical_path(tree):
    """The chain of spans holding the most time, from the root down."""
    best = []

    def visit(node, path, elapsed):
        path = path + [node["name"]]
        elapsed = elapsed + node["duration_ms"]
        if not node.get("children") and (not best or elapsed > best[0][0]):
            best.append((elapsed, path))
        for child in node.get("children", []):
            visit(child, path, elapsed)

    visit(tree, [], 0)
    return best[-1][1] if best else []


# --- the scripted run ---------------------------------------------------

MODEL = "demo-chat-1"
USAGE = [  # input tokens grow with the history, as they do in a real run
    {"input_tokens": 1200, "output_tokens": 60},
    {"input_tokens": 1320, "output_tokens": 45},
    {"input_tokens": 1400, "output_tokens": 180},
]
SCRIPT = [
    {"tool": "search_docs", "arguments": {"query": "refund window"}},
    {"tool": "lookup_order", "arguments": {"order": "A-1042"}},
    {"answer": "Refunds are allowed within 30 days; order A-1042 is 12 days old."},
]


class ToolError(RuntimeError):
    pass


def search_docs(query):
    return "Refunds: 30 days from delivery. Returns: unused items only."


def lookup_order(order):
    """Fails once, the way a flaky upstream does, then answers."""
    lookup_order.calls += 1
    if lookup_order.calls == 1:
        raise ToolError("upstream 503")
    return {"order": order, "age_days": 12}


lookup_order.calls = 0
TOOLS = {"search_docs": search_docs, "lookup_order": lookup_order}


def call_tool(rec, parent, name, arguments, attempts=2):
    """Run a tool with retries. Each attempt is its own span, a sibling of the last."""
    for attempt in range(1, attempts + 1):
        with rec.span("execute_tool " + name, parent=parent, kind="INTERNAL", latency_ms=45,
                      **{"gen_ai.operation.name": "execute_tool",
                         "gen_ai.tool.name": name,
                         "gen_ai.tool.call.id": "%s-%d" % (name, attempt),
                         "retry.attempt": attempt}) as span:
            try:
                result = TOOLS[name](**arguments)
                span.set(**{"gen_ai.tool.call.result": json.dumps(result)[:120]})
                return result
            except ToolError as exc:
                span.error("ToolError", str(exc))
                if attempt == attempts:
                    raise


def run(rec=None):
    rec = rec or Recorder()
    with rec.span("invoke_agent triage-agent", kind="INTERNAL", latency_ms=12,
                  **{"gen_ai.operation.name": "invoke_agent",
                     "gen_ai.agent.name": "triage-agent"}) as run_span:
        history = [{"role": "user", "content": "Can I refund order A-1042?"}]
        for step, reply in enumerate(SCRIPT):
            with rec.span("chat " + MODEL, parent=run_span, kind="CLIENT",
                          latency_ms=[820, 910, 540][step],
                          **{"gen_ai.operation.name": "chat",
                             "gen_ai.request.model": MODEL,
                             "gen_ai.usage.input_tokens": USAGE[step]["input_tokens"],
                             "gen_ai.usage.output_tokens": USAGE[step]["output_tokens"]}) as call:
                if "tool" in reply:
                    call.set(**{"gen_ai.response.finish_reasons": ["tool_calls"]})
                    result = call_tool(rec, call, reply["tool"], reply["arguments"])
                    history.append({"role": "tool", "content": json.dumps(result)})
                else:
                    call.set(**{"gen_ai.response.finish_reasons": ["stop"]})
                    history.append({"role": "assistant", "content": reply["answer"]})
        totals = run_tokens(rec.tree())
        run_span.set(**{"gen_ai.usage.input_tokens": totals["input"],
                        "gen_ai.usage.output_tokens": totals["output"]})
    return rec


# --- demo ---------------------------------------------------------------


def print_tree(node, depth=0):
    tokens = node["attributes"].get("gen_ai.usage.input_tokens")
    bits = [node["status"].replace("STATUS_CODE_", ""), "%d ms" % node["duration_ms"]]
    if tokens is not None:
        bits.append("%d in / %d out" % (tokens, node["attributes"].get(
            "gen_ai.usage.output_tokens", 0)))
    if node["attributes"].get("error.type"):
        bits.append("error=" + str(node["attributes"]["error.type"]))
    print("  " * depth + node["name"] + "  [" + ", ".join(bits) + "]")
    for child in node.get("children", []):
        print_tree(child, depth + 1)


if __name__ == "__main__":
    rec = run()
    tree = rec.tree()
    if "--json" in sys.argv:
        print(json.dumps(rec.to_otlp(), indent=2))
        raise SystemExit(0)
    print_tree(tree)
    print()
    print("tokens for the run:", run_tokens(tree))
    print("rollup problems:", check_token_rollup(tree) or "none")
    for failure in failures(tree):
        print("failed:", " > ".join(failure["path"]), "-", failure["error.type"])
    print("slowest path:", " > ".join(critical_path(tree)))
