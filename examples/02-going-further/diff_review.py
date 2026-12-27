"""Review an AI-written diff before you commit it: the checklist from chapter 16.

Parses a unified diff and flags the failure modes AI-written code is known
for: deleted tests, code changed with no tests touched, dependency changes,
secret-looking strings, leftover debug statements and diffs too big to
review well. You still read every line; this decides where to look first.

Runs offline: no model calls, works on any unified diff.
"""
import re

SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|api[_-]?key\s*=\s*['\"][^'\"]{8,})",
    re.IGNORECASE,
)
DEBUG_RE = re.compile(r"^\s*(print\(|console\.log\(|debugger;|pdb\.set_trace\()")
DEPENDENCY_FILES = {
    "requirements.txt", "pyproject.toml", "package.json", "package-lock.json",
    "gemfile", "go.mod", "cargo.toml",
}


def parse_files(diff_text):
    """Split a unified diff into {filename: {"added": [...], "removed": [...]}}."""
    files = {}
    current = None
    for line in diff_text.splitlines():
        if line.startswith("+++"):
            name = line[3:].strip()
            if name.startswith("b/"):
                name = name[2:]
            current = name
            files.setdefault(current, {"added": [], "removed": []})
        elif line.startswith("---"):
            continue
        elif current is not None and line.startswith("+"):
            files[current]["added"].append(line[1:])
        elif current is not None and line.startswith("-"):
            files[current]["removed"].append(line[1:])
    return files


def review(diff_text, max_lines=400):
    """Return a list of findings: {"severity": high|medium, "message": str}."""
    files = parse_files(diff_text)
    if not files:
        return [{"severity": "high", "message": "no file changes found in this diff"}]
    findings = []

    total = sum(len(f["added"]) + len(f["removed"]) for f in files.values())
    if total > max_lines:
        findings.append({
            "severity": "high",
            "message": f"{total} changed lines across {len(files)} files; too big to review well, split it",
        })

    test_files = [n for n in files if "test" in n.lower()]
    code_files = [n for n in files if "test" not in n.lower()]
    for name in test_files:
        if files[name]["removed"]:
            findings.append({
                "severity": "high",
                "message": f"deleted test lines in {name}; ask why before anything else",
            })
    if code_files and not test_files:
        findings.append({
            "severity": "medium",
            "message": "code changed but no tests touched; add or run tests for this change",
        })

    for name, f in files.items():
        for line in f["added"]:
            if SECRET_RE.search(line):
                findings.append({
                    "severity": "high",
                    "message": f"secret-looking string added in {name}; use environment config (chapter 10)",
                })
                break
        for line in f["added"]:
            if DEBUG_RE.match(line):
                findings.append({
                    "severity": "medium",
                    "message": f"debug statement left in {name}: {line.strip()[:40]}",
                })
                break
        base = name.rsplit("/", 1)[-1].lower()
        if base in DEPENDENCY_FILES:
            findings.append({
                "severity": "medium",
                "message": f"dependency file {name} changed; check what was added and why",
            })
    return findings


if __name__ == "__main__":
    sample = """+++ b/app/auth.py
@@
+api_key = "sk-1234567890abcdef1234"
+print("debugging", user)
+++ b/tests/test_auth.py
@@
-def test_expired_token():
-    assert False
"""
    for f in review(sample):
        print(f"[{f['severity']}] {f['message']}")
