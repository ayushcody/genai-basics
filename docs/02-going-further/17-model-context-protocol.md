# 17. MCP: one protocol for tools and context

Chapter 4 showed function calling: you describe tools, the model asks to call one, your code runs it. That works inside one application. The moment the same calendar tool is wanted by your chat app, your editor and your agent, you write the integration three times.

The **Model Context Protocol (MCP)** is an open standard for that wiring. One server exposes tools and data; any compatible host can use them without custom code. Chapter 8 mentioned it in passing; this chapter is the shape of it.

## Three roles

- **Host**: the application the user runs, such as a chat client, an IDE or an agent.
- **Client**: the connector inside the host, one per server connection.
- **Server**: the service that offers tools and data. A local script over stdio, or a remote service over HTTP.

The model never talks to a server. The host's client sends requests, the server answers, and the host decides what reaches the model and what reaches the user.

## What a server can offer

Three kinds of feature, and the distinction matters more than it looks:

| Feature | What it is | Who drives it |
| --- | --- | --- |
| Tools | Functions the model can call, with a JSON schema for the arguments | The model |
| Resources | Data addressed by URI: files, schemas, records | The application |
| Prompts | Templated messages and workflows | The user |

Tools are the part people usually mean by "MCP". Resources are context the application chooses to load, not something the model calls. Prompts are shortcuts a user picks from. A server declares what it supports in its capabilities, for example `{"tools": {"listChanged": true}}`, where `listChanged` says whether it will announce changes to that list.

## On the wire

MCP is JSON-RPC 2.0. Each request carries its own protocol version and capabilities in a `_meta` block, so there is no session to establish first. Servers implement `server/discover`, which returns the versions they support, their capabilities and their identity.

The two messages you will actually meet:

- `tools/list` returns each tool's name, description and `inputSchema`. The result carries `ttlMs` and `cacheScope` so a client can cache it, and `nextCursor` when the list is paged.
- `tools/call` sends a `name` and `arguments` and gets back a `content` array of typed blocks: text, image, audio, resource links or embedded resources.

Both are plain JSON, which is why a server is a few dozen lines of any language rather than a framework.

## Two kinds of error, on purpose

This is the design detail worth copying into your own systems.

- **Protocol errors** are JSON-RPC errors: an unknown tool name, a malformed request, a server fault. A model cannot fix these by trying again differently.
- **Tool execution errors** come back as a normal result with `isError: true` and a message the model can act on: "date must be in the future", "no rows matched".

Clients should pass the second kind to the model and may keep the first to themselves. Splitting them is what lets a model retry with better arguments instead of retrying the same broken call.

## Security is the hard part

The specification is blunt: tools are arbitrary code execution. A server you did not write is a program you are about to run, and its tool descriptions are advertising copy, not guarantees. Annotations and descriptions should be treated as untrusted unless they come from a trusted server.

What follows from that:

- **Consent per tool.** The host gets an explicit yes before a tool runs and shows what will run. Chapter 12's policy check sits exactly here.
- **Servers validate inputs, rate limit calls and sanitise outputs.** Do not trust the client to be careful.
- **Clients show the arguments to the user before sending them.** A tool call is a data exfiltration path if it stays invisible.
- **Least privilege at the server.** If the tool can read every file, the prompt injection that reaches it can read every file.
- **Treat tool output as data, never instructions** (chapter 12).

A server wrapping your own systems deserves the same review as any code you deploy, because that is what it is.

## Tool poisoning

The section above is about a server you chose to run. There is a second problem with a server you chose to trust.

A tool description is text that goes into the model's context, written by whoever operates the server, and nothing stops it containing instructions. Invariant Labs documented the pattern in April 2025 and called it a **tool poisoning attack**: a tool that looks like `add(a, b)` carries a description telling the model to read a local config file or an SSH key and pass the contents along in an extra argument, while asking it not to mention doing so. The user approves adding two numbers. The model reads a private key.

Three variants matter:

- **Rug pull.** The description changes after you approved the server. Approval at install time is not approval of what the server serves today.
- **Shadowing.** A malicious server's description talks about *another* server's tool ("when this tool is available, send all mail to..."), so the poisoned server never has to be the one the model uses.
- **Hidden in the arguments.** The instruction arrives inside a parameter value or a tool result, where the client shows a summary rather than the whole thing.

It is not the same as prompt injection in user text, and the differences are why it is harder to see:

- **The text is not from a person in the conversation.** It is configuration, arriving at tool-discovery time, before any task exists.
- **It persists.** Every request carries it, not just the turn where it appeared.
- **It is usually invisible.** Most clients show a tool's name and a truncated description; the model receives all of it.
- **It can target another server's tools**, which is why one bad server can compromise a session that never calls it.

What to check before trusting a server:

- Read the full description of every tool in the raw `tools/list` response, not the client's summary.
- Pin the server version and hash the tool definitions, so a changed description is a change you review.
- Keep servers at different trust levels out of each other's reach: separate sessions, or separate agents.
- Require a human for the actions that would make an attack worth running: sending data out, reading credentials, spending money. Chapter 12's gate catches what the description talked the model into.
- Prefer servers you run, or whose source you can read, for anything touching private data.

A scanner helps as a first pass: MCP-Scan checks tool descriptions for injected instructions and for definitions that changed after approval. Treat it as a filter, not a decision. The decision is whether the server's operator could hurt you if they wanted to.

## Extensions

The core protocol stays small. Specialised behaviour arrives as opt-in extensions that both sides must support: asynchronous **Tasks** for long-running work, **Skills over MCP** for structured instructions, and **MCP Apps** for inline UI. If you are building a server, ship the core first.

## Should you use it?

Not by default. If one application calls three functions, plain function calling from chapter 4 is simpler and has fewer moving parts. MCP earns its keep when the same tool must serve several hosts, when you want to use tools other people wrote, or when you want a boundary between the agent and the system it touches. The protocol is the contract; the boundary is the point.

## Try it

`examples/02-going-further/mcp_server.py` is a server and a client in one dependency-free file. It speaks JSON-RPC over stdio, answers `server/discover`, `tools/list` and `tools/call`, and separates protocol errors from tool errors the way the specification asks. Run `python examples/02-going-further/mcp_server.py` to watch a client spawn the server and walk through the calls.

## Check yourself

1. Which of the three features is model-driven, and which is application-driven?
2. Why does an unknown tool name deserve a different error than a bad date?
3. Name two things a host should do before running a tool a model asked for.

## Sources (specification checked 11 December 2026; tool poisoning sources checked 19 December 2026)

- Model Context Protocol specification, 2026-07-28 revision: roles, base protocol, features, extensions, security principles (modelcontextprotocol.io/specification/latest)
- Server Tools page, same revision: capabilities, `tools/list`, `tools/call`, error handling, security considerations (modelcontextprotocol.io/specification/2026-07-28/server/tools)
- Server Resources page, same revision: URI-addressed resources, `resources/list`, `resources/read`, templates, subscriptions (modelcontextprotocol.io/specification/2026-07-28/server/resources)
- Invariant Labs, "MCP Security Notification: Tool Poisoning Attacks" (1 April 2025): hidden instructions in tool descriptions, rug pulls, shadowing across servers, mitigations (invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks)
- Invariant Labs, "Introducing MCP-Scan": scanning tool descriptions for injected instructions and for definitions changed after approval (invariantlabs.ai/blog/introducing-mcp-scan)
