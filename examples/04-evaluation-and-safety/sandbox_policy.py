"""Running code an agent wrote, without trusting it.

Runs offline, standard library only:

    python sandbox_policy.py

Two controls, because neither is enough alone:

1. A pre-flight policy check on the source, before anything runs.
2. A capped subprocess: wall clock, scrubbed environment, its own directory,
   output ceiling. The caps catch what the policy cannot see, like a loop that
   never ends.

Then the part most agent demos skip: verify the artefact instead of reading the
model's claim that it wrote one.
"""

import ast
import os
import subprocess
import sys
import tempfile
import time

ALLOWED_IMPORTS = {"math", "json", "csv", "io", "re", "statistics", "decimal",
                   "datetime", "collections", "itertools", "functools",
                   "random", "string", "textwrap"}

# Calls that hand control to something outside the sandbox.
DENIED_CALLS = {"eval", "exec", "compile", "__import__", "input", "breakpoint",
                "globals", "locals", "vars", "memoryview"}

# Attribute names that touch the machine.
DENIED_ATTRS = {"system", "popen", "spawn", "spawnl", "spawnv", "execv", "execvp",
                "remove", "unlink", "rmtree", "chmod", "chown", "walk", "fork",
                "kill", "connect", "socket", "urlopen", "getenv"}

BUDGET = {"wall_seconds": 2.0, "max_files": 5, "max_file_bytes": 200_000,
          "max_output_bytes": 2_000}


def scan(source):
    """Static policy check. Returns (verdict, findings) where verdict is allow, review or deny."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return "deny", [("SYNTAX", "line %s: %s" % (exc.lineno, exc.msg))]

    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root not in ALLOWED_IMPORTS:
                    findings.append(("IMPORT", "line %d: import %s" % (node.lineno, alias.name)))
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root not in ALLOWED_IMPORTS:
                findings.append(("IMPORT", "line %d: from %s" % (node.lineno, node.module)))
        elif isinstance(node, ast.Call):
            name = getattr(node.func, "id", None)
            if name in DENIED_CALLS:
                findings.append(("CALL", "line %d: %s()" % (node.lineno, name)))
            if name == "open":
                target = node.args[0] if node.args else None
                literal = getattr(target, "value", None) if isinstance(target, ast.Constant) else None
                if not isinstance(literal, str):
                    findings.append(("REVIEW", "line %d: open() with a computed path" % node.lineno))
                elif os.path.isabs(literal) or ".." in literal.split(os.sep):
                    findings.append(("DENY", "line %d: open(%r) leaves the sandbox" % (node.lineno, literal)))
            if isinstance(node.func, ast.Attribute) and node.func.attr in DENIED_ATTRS:
                findings.append(("DENY", "line %d: .%s()" % (node.lineno, node.func.attr)))
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("__") and node.attr.endswith("__") and node.attr != "__name__":
                findings.append(("DENY", "line %d: dunder access .%s" % (node.lineno, node.attr)))

    codes = {code for code, _ in findings}
    if "DENY" in codes or "IMPORT" in codes or "CALL" in codes:
        return "deny", findings
    if "REVIEW" in codes:
        return "review", findings
    return "allow", findings


def run_with_caps(source, budget=None):
    """Run the source in a capped subprocess. Only call this for code that passed scan()."""
    budget = dict(BUDGET, **(budget or {}))
    with tempfile.TemporaryDirectory() as workdir:
        path = os.path.join(workdir, "main.py")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(source)

        env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": workdir,
               "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}
        started = time.monotonic()
        try:
            completed = subprocess.run(
                [sys.executable, "-I", "-S", "main.py"],
                cwd=workdir, env=env, capture_output=True, text=True,
                timeout=budget["wall_seconds"],
            )
            status, code, out, err = "ok", completed.returncode, completed.stdout, completed.stderr
            if code != 0:
                status = "error"
        except subprocess.TimeoutExpired as exc:
            status, code = "timeout", None
            out = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err = (exc.stderr or b"").decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        elapsed = time.monotonic() - started

        files = []
        for name in sorted(os.listdir(workdir)):
            if name == "main.py":
                continue
            full = os.path.join(workdir, name)
            files.append({"name": name, "bytes": os.path.getsize(full)})
        artefacts = {}
        for entry in files:
            with open(os.path.join(workdir, entry["name"]), encoding="utf-8", errors="replace") as handle:
                artefacts[entry["name"]] = handle.read()[:2000]

        output = out + err
        raw_bytes = len(output.encode("utf-8"))
        capped = raw_bytes > budget["max_output_bytes"]
        if capped:
            output = output[: budget["max_output_bytes"]] + "\n[output capped]"

        return {"status": status, "exit_code": code, "seconds": round(elapsed, 2),
                "output": output, "output_bytes": raw_bytes,
                "output_capped": capped, "files": files, "artefacts": artefacts,
                "over_file_budget": len(files) > budget["max_files"]
                                    or any(f["bytes"] > budget["max_file_bytes"] for f in files)}


def verify(result, filename, must_contain):
    """Check the artefact, not the model's sentence about the artefact."""
    body = result["artefacts"].get(filename)
    if body is None:
        return False, "no %s in the sandbox after the run" % filename
    if must_contain not in body:
        return False, "%s does not contain %r" % (filename, must_contain)
    return True, "%s contains %r" % (filename, must_contain)


SNIPPETS = [
    ("benign", '''
import csv, io
rows = list(csv.DictReader(io.StringIO("item,qty,price\\nmug,3,250\\nplate,2,120\\n")))
total = sum(int(r["qty"]) * int(r["price"]) for r in rows)
with open("summary.txt", "w") as f:
    f.write("total,%d\\n" % total)
print("wrote summary for", len(rows), "rows")
'''),
    ("exfil", '''
import socket
s = socket.socket()
s.connect(("203.0.113.9", 4444))
print("connected")
'''),
    ("escape", '''
print(open("/etc/passwd").read()[:80])
'''),
    ("shell", '''
import subprocess
subprocess.run(["ls", "/"])
print("listed")
'''),
    ("hang", '''
print("starting")
while True:
    pass
'''),
    ("flood", '''
for i in range(20000):
    print("row %d %s" % (i, "x" * 40))
'''),
]


def main():
    print("Code an agent wrote: what the policy stops, what the caps stop\n")
    print("Pre-flight policy: allowed imports are %s" % ", ".join(sorted(ALLOWED_IMPORTS)))
    print("Budget per run: %.1fs wall clock, %d files, %d bytes of output\n"
          % (BUDGET["wall_seconds"], BUDGET["max_files"], BUDGET["max_output_bytes"]))

    print("%-8s %-8s %-34s %-8s %-6s %s"
          % ("snippet", "verdict", "first finding", "run", "secs", "files"))
    results = {}
    for name, source in SNIPPETS:
        verdict, findings = scan(source)
        first = findings[0][1] if findings else "-"
        if verdict == "allow":
            result = run_with_caps(source)
            results[name] = result
            files = ",".join(f["name"] for f in result["files"]) or "-"
            print("%-8s %-8s %-34s %-8s %-6s %s"
                  % (name, verdict, first[:34], result["status"], result["seconds"], files))
        else:
            print("%-8s %-8s %-34s %-8s %-6s %s" % (name, verdict, first[:34], "not run", "-", "-"))
    print()

    print("What the caps caught that the policy could not:")
    hang = results.get("hang")
    if hang:
        print("   hang: policy allowed it, wall clock stopped it after %.1fs (%s)"
              % (hang["seconds"], hang["status"]))
    flood = results.get("flood")
    if flood:
        print("   flood: %d bytes of output, capped to %d, %s"
              % (flood["output_bytes"], BUDGET["max_output_bytes"],
                 "capped" if flood["output_capped"] else "not capped"))
    print()

    print("Verifying the artefact instead of the claim:")
    benign = results.get("benign")
    if benign:
        ok, why = verify(benign, "summary.txt", "total,990")
        print("   summary.txt total,990 -> %s (%s)" % ("verified" if ok else "NOT verified", why))
        ok, why = verify(benign, "report.txt", "total")
        print("   report.txt exists     -> %s (%s)" % ("verified" if ok else "NOT verified", why))
    print()

    print("The arithmetic of a budget, before you run a thousand of these:")
    per_run = BUDGET["wall_seconds"]
    print("   1 run at the cap: %.1fs CPU" % per_run)
    print("   100 runs, worst case, all hitting the cap: %.0fs = %.1f minutes" % (per_run * 100, per_run * 100 / 60))
    print("   queue of 100 at 4 workers: %.1f minutes of wall clock" % (per_run * 100 / 4 / 60))
    print()
    print("A policy check and a timeout are the cheap layers. The expensive ones, for anything")
    print("that touches a real machine: a container or VM per run, no network namespace, a")
    print("read-only mount, and a separate user. This script is a teaching harness, not that.")


if __name__ == "__main__":
    main()
