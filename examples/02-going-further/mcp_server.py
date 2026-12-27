"""A minimal MCP server, and a client for it, in one dependency-free file. (Chapter 17)

Shows: JSON-RPC 2.0 over stdio, server/discover, tools/list, tools/call, and
the specification's two error channels: protocol errors come back as JSON-RPC
errors, tool failures come back as a normal result with isError: true.

This is a teaching subset of the Model Context Protocol, 2026-07-28 revision.
It implements the core tool flow and leaves out pagination, caching hints,
subscriptions, prompts, resources and the HTTP transport.

Run:
    python mcp_server.py            # demo: a client spawns the server and calls it
    python mcp_server.py --serve    # just the server, JSON-RPC on stdin/stdout
"""

import json
import subprocess
import sys
from datetime import datetime, timezone

PROTOCOL_VERSION = "2026-07-28"


# --- The tools this server offers ---

def word_count(text):
    words = text.split()
    return f"{len(words)} words, {len(text)} characters"


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


TOOLS = [
    {
        "name": "word_count",
        "description": "Count the words and characters in a piece of text.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to measure."},
            },
            "required": ["text"],
        },
    },
    {
        "name": "now_utc",
        "description": "Get the current date and time in UTC.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]

HANDLERS = {"word_count": word_count, "now_utc": now_utc}


def text_result(text, is_error=False):
    """The result shape for a tool call: typed content blocks plus an error flag."""
    return {
        "resultType": "complete",
        "content": [{"type": "text", "text": text}],
        "isError": is_error,
    }


def handle(message):
    """Handle one JSON-RPC message. Returns a response dict, or None for a notification."""
    request_id = message.get("id")
    if request_id is None:  # a notification gets no reply
        return None
    method = message.get("method")
    params = message.get("params") or {}

    def ok(result):
        return {"jsonrpc": "2.0", "id": request_id, "result": result}

    def error(code, text):
        return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": text}}

    # Every request must say which protocol version it speaks, per the specification.
    meta = params.get("_meta") or {}
    version = meta.get("io.modelcontextprotocol/protocolVersion")
    if version != PROTOCOL_VERSION:
        return error(-32600, f"expected protocolVersion {PROTOCOL_VERSION}, got {version!r}")

    if method == "server/discover":
        return ok({
            "resultType": "complete",
            "supportedVersions": [PROTOCOL_VERSION],
            "capabilities": {"tools": {}},
            "_meta": {
                "io.modelcontextprotocol/serverInfo": {"name": "example-server", "version": "1.0.0"},
            },
            "instructions": "Two tools: word_count and now_utc.",
        })

    if method == "tools/list":
        return ok({"resultType": "complete", "tools": TOOLS})

    if method == "tools/call":
        name = params.get("name")
        handler = HANDLERS.get(name)
        if handler is None:
            # Protocol error: the model cannot fix a tool that does not exist.
            return error(-32602, f"Unknown tool: {name}")
        arguments = params.get("arguments") or {}
        try:
            return ok(text_result(handler(**arguments)))
        except Exception as exc:
            # Tool execution error: the model can often fix its own arguments.
            return ok(text_result(f"{type(exc).__name__}: {exc}", is_error=True))

    return error(-32601, f"Method not found: {method}")


def serve(stdin=sys.stdin, stdout=sys.stdout):
    """Read one JSON-RPC message per line, write one response per line."""
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError as exc:
            stdout.write(json.dumps({
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"parse error: {exc}"},
            }) + "\n")
            stdout.flush()
            continue
        response = handle(message)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()


class StdioClient:
    """The smallest useful MCP client: one request, one response, over a pipe."""

    def __init__(self, command):
        self.proc = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self.next_id = 0

    def request(self, method, params=None):
        self.next_id += 1
        body = dict(params or {})
        body["_meta"] = {
            "io.modelcontextprotocol/protocolVersion": PROTOCOL_VERSION,
            "io.modelcontextprotocol/clientInfo": {"name": "example-client", "version": "1.0.0"},
            "io.modelcontextprotocol/clientCapabilities": {},
        }
        self.proc.stdin.write(json.dumps({
            "jsonrpc": "2.0",
            "id": self.next_id,
            "method": method,
            "params": body,
        }) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError("server closed the connection")
        return json.loads(line)

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=5)


def demo():
    client = StdioClient([sys.executable, __file__, "--serve"])
    try:
        print("server/discover")
        print(json.dumps(client.request("server/discover"), indent=2))

        print("\ntools/list")
        for tool in client.request("tools/list")["result"]["tools"]:
            print(f"  {tool['name']}: {tool['description']}")

        print("\ntools/call word_count")
        print(json.dumps(client.request("tools/call", {
            "name": "word_count",
            "arguments": {"text": "MCP is a protocol for tools."},
        }), indent=2))

        print("\ntools/call with a misspelled argument: a tool execution error")
        print(json.dumps(client.request("tools/call", {
            "name": "word_count",
            "arguments": {"txt": "typo"},
        }), indent=2))

        print("\ntools/call with an unknown tool: a protocol error")
        print(json.dumps(client.request("tools/call", {
            "name": "no_such_tool",
            "arguments": {},
        }), indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    if "--serve" in sys.argv[1:]:
        serve()
    else:
        demo()
