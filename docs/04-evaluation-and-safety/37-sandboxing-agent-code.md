# 37. Running code an agent wrote, without trusting it

Chapter 12 decides whether an action is allowed before a tool runs. This chapter is about the tool that runs code: the model writes Python, the runtime executes it, and the artefact comes back. That is the most useful capability an agent can have and the one that turns a bad prompt into a deleted directory.

The mistake to avoid is treating generated code as code you wrote. It is untrusted input that happens to be executable, and it deserves the same posture as a file downloaded from a stranger.

## Three layers, in order

1. **Policy before the run.** Read the source and decide whether it may run at all.
2. **Caps during the run.** Wall clock, output size, files, memory, and an environment with nothing useful in it.
3. **Verification after the run.** Check the artefact the model claims it produced, not the sentence in which it claims it.

Each layer catches what the one before it cannot. That is the whole design: no single check is a sandbox.

## What a policy check can see

Parse the code, do not grep it. `examples/04-evaluation-and-safety/sandbox_policy.py` walks the AST and flags:

- **imports outside an allowlist**: `socket`, `subprocess`, `os`, `shutil`, `requests`. The allowlist is the point: `math`, `json`, `csv`, `re`, `statistics`, `datetime`.
- **calls that hand over control**: `eval`, `exec`, `compile`, `__import__`, `input`.
- **`open()` with a path that leaves the working directory**: an absolute path, or one containing `..`.
- **attribute access to the machine**: `.system()`, `.popen()`, `.rmtree()`, `.connect()`.
- **dunder access** (`x.__class__`, `().__class__.__bases__`), which is how allowlists are walked around.

The verdict is `allow`, `review` or `deny`, and only `allow` runs automatically. `review` means a computed `open()` path or something else a static check cannot settle, and it goes to a human or to a stricter runtime.

## What a policy check cannot see

Plenty. A loop that never ends contains no forbidden import. Neither does code that prints a megabyte, allocates a gigabyte, or recurses until the stack dies. Static checks read syntax, and these are behaviours.

That is why the caps exist, and why the example prints them separately from the policy:

| Snippet | Policy | Run | What happened |
| --- | --- | --- | --- |
| benign totals | allow | ok, 0.01s | wrote `summary.txt` |
| `import socket` | deny, import | not run | policy stopped it |
| `open("/etc/passwd")` | deny, path | not run | policy stopped it |
| `import subprocess` | deny, import | not run | policy stopped it |
| `while True: pass` | allow | timeout, 2.0s | wall clock stopped it |
| 20,000 printed rows | allow | ok, capped | 1,008,890 bytes cut to 2,000 |

Two of the six passed the policy and were stopped by the caps. That is the normal case, not an edge case.

## The caps worth having

- **Wall clock.** The single most valuable one. Every runaway loop, every stuck network call and every accidental `while True` becomes a timeout instead of an incident. Pick it from the p99 of legitimate runs, not from hope.
- **Output size.** A model that prints a million rows spends your context on it and can hang the client. Truncate at the boundary and tell the model it was truncated.
- **Files and bytes.** Cap how many files the run may create and how large each may be, then list them afterwards. A run that writes 4,000 files is not doing what you asked.
- **Memory.** A hard limit at the process level, if your runtime supports it. Python will happily allocate until the box swaps.
- **Environment.** Start from an empty environment with `PATH`, `HOME` pointing at the working directory, and nothing else. No API keys, no cloud credentials, no proxy settings. A subprocess inherits everything you have unless you take it away.
- **Directory.** A fresh temporary directory per run, as the working directory, deleted afterwards.
- **Network.** Off, if you can. In Python, an allowlist of imports is a proxy for this, not a substitute: a container with no route is the control.

## Verify the artefact, not the claim

The model says it wrote a summary. That sentence is not evidence. The example checks the file:

```
summary.txt contains 'total,990' -> verified
report.txt exists              -> NOT verified (no report.txt in the sandbox after the run)
```

This is the same rule as chapter 21's browser agents and chapter 33's document extraction: read the state that the work should have changed. A verification step also catches the quiet failures, where the code ran, exited zero and wrote the wrong number.

## The honest limits of this example

The example is a teaching harness. It runs the snippet with the same interpreter and the same user as the script, in a temporary directory. That stops an accidental loop and a careless path, and it does not stop a determined attacker: a policy allowlist can be walked around, and a subprocess can read anything your user can read.

For anything that touches a real machine, the layers are:

- a container or microVM per run, not a subprocess;
- a read-only root filesystem, and one writable directory mounted in;
- no network namespace, or an egress proxy that logs;
- a separate unprivileged user;
- CPU, memory and process-count limits enforced by the runtime, not the language;
- a short wall clock, and a queue that drops work rather than growing.

Say which of these you have. "It runs in a sandbox" is not a sentence anyone can check.

## Budget arithmetic

Before you run a thousand of these, do the arithmetic in the example:

- one run at the cap: 2 seconds of CPU;
- 100 runs where everything hits the cap: 200 seconds, about 3.3 minutes of CPU;
- the same 100 across 4 workers: about 0.8 minutes of wall clock.

The cap is what makes that number bounded. Without it, the worst case is not a number, and a queue with an unbounded worst case eventually meets it.

## Try it

`examples/04-evaluation-and-safety/sandbox_policy.py` runs offline. Remove `socket` from the denied imports and watch the exfiltration snippet get through the policy and then fail for a different reason. Raise `wall_seconds` to 10 and watch the hang snippet sit there, which is what a missing timeout looks like from the outside.

## Check yourself

1. Why does the loop snippet pass a policy check, and which layer is responsible for it?
2. Name three things a subprocess inherits from its parent that you have to take away by hand.
3. The code exited 0 and printed "done". What have you verified, and what have you not?
4. Your runtime runs generated code in the same container as the app. What is the smallest change that meaningfully reduces the damage?

## Sources (checked 25 December 2026)

- Python documentation, `subprocess` (docs.python.org/3/library/subprocess.html): `timeout`, `env`, `cwd` and `-I` isolated mode, which is what the example uses for its caps.
- OWASP Gen AI Security Project, LLM Top 10 (genai.owasp.org/llm-top-10/): excessive agency and the risks of giving a model tools that act on real systems.
