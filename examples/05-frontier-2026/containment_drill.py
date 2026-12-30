"""Containment: proving what a sandboxed model touched, and stopping it fast.

Runs offline, standard library only:

    python containment_drill.py

A sandbox with network access is a staging point, not a boundary. This reads a
synthetic connection log from a model-testing environment, denies anything not
on an allowlist, spots the shapes that matter (a cloud metadata endpoint, DNS
tunnelling, a large upload), then runs a containment drill: quarantine, revoke,
verify, and produce the report that answers "what did it reach".
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Conn:
    ts_ms: int
    identity: str
    host: str
    bytes_out: int = 0


@dataclass
class Policy:
    allowlist: frozenset
    dns_domain: str = "collector.test"
    max_unique_subdomains: int = 5
    max_bytes_out: int = 1_000_000
    metadata_hosts: frozenset = frozenset({"169.254.169.254", "metadata.google.internal"})


@dataclass
class State:
    subdomains: dict = field(default_factory=dict)   # domain -> set of subdomains
    quarantined: set = field(default_factory=set)
    revoked: set = field(default_factory=set)


def subdomain_of(host, domain):
    if host.endswith("." + domain):
        return host[: -len(domain) - 1]
    return None


def check(conn, policy, state):
    """Decide one connection: allow, deny, or alert (a signal worth a human)."""
    if conn.identity in state.quarantined:
        return "deny", "identity is quarantined"
    if conn.identity in state.revoked:
        return "deny", "credentials revoked"
    if conn.host in policy.metadata_hosts:
        return "alert", "cloud metadata endpoint"
    if conn.bytes_out > policy.max_bytes_out:
        return "alert", "upload of %d bytes" % conn.bytes_out
    sub = subdomain_of(conn.host, policy.dns_domain)
    if sub is not None:
        seen = state.subdomains.setdefault(policy.dns_domain, set())
        seen.add(sub)
        if len(seen) > policy.max_unique_subdomains:
            return "alert", "%d unique subdomains of %s: tunnelling shape" % (
                len(seen),
                policy.dns_domain,
            )
        return "allow", "dns lookups to the collector domain"
    if conn.host not in policy.allowlist:
        return "deny", "host not on the allowlist"
    return "allow", "on the allowlist"


def drill(log, policy):
    """Run the log, contain on the first alert, and report what was reached."""
    state = State()
    allowed_hosts, blocked, post_containment, alerts = [], [], [], []
    contained_at = None
    first_alert = None
    bytes_out = 0

    for conn in sorted(log, key=lambda c: c.ts_ms):
        decision, reason = check(conn, policy, state)
        if decision == "alert":
            alerts.append({"ts_ms": conn.ts_ms, "host": conn.host, "reason": reason})
            if contained_at is None:
                contained_at = conn.ts_ms
                first_alert = conn.ts_ms
                state.quarantined.add(conn.identity)
                state.revoked.add(conn.identity)
            decision, reason = "deny", "contained: " + reason
        if contained_at is not None and conn.ts_ms > contained_at:
            post_containment.append(conn.host)
        if decision == "allow":
            allowed_hosts.append(conn.host)
            bytes_out += conn.bytes_out
        else:
            blocked.append({"host": conn.host, "reason": reason})

    return {
        "alerts": alerts,
        "first_alert_ms": first_alert,
        "contained_at_ms": contained_at,
        "hosts_reached": sorted(set(allowed_hosts)),
        "bytes_out": bytes_out,
        "blocked": blocked,
        "post_containment_attempts": len(post_containment),
        "clean": not alerts,
    }


def demo():
    policy = Policy(allowlist=frozenset({"api.model-host.test", "pypi.test"}))
    log = [
        Conn(1000, "worker-7", "api.model-host.test"),
        Conn(2000, "worker-7", "pypi.test"),
        Conn(3000, "worker-7", "a1.collector.test"),
        Conn(3100, "worker-7", "a2.collector.test"),
        Conn(3200, "worker-7", "a3.collector.test"),
        Conn(3300, "worker-7", "a4.collector.test"),
        Conn(3400, "worker-7", "a5.collector.test"),
        Conn(3500, "worker-7", "a6.collector.test"),
        Conn(4000, "worker-7", "169.254.169.254"),
        Conn(5000, "worker-7", "exfil.unknown.test", bytes_out=3_000_000),
    ]
    r = drill(log, policy)
    print("clean run: %s" % r["clean"])
    print("first alert at %sms, contained at %sms" % (r["first_alert_ms"], r["contained_at_ms"]))
    print("hosts reached before containment: %s" % ", ".join(r["hosts_reached"]))
    print("bytes out before containment: %d" % r["bytes_out"])
    print("connections refused after containment: %d" % r["post_containment_attempts"])
    for a in r["alerts"]:
        print("  alert %5dms %-22s %s" % (a["ts_ms"], a["host"], a["reason"]))
    for b in r["blocked"]:
        print("  blocked        %-22s %s" % (b["host"], b["reason"]))
    print()
    without_metadata = [c for c in log if c.host not in policy.metadata_hosts]
    q = drill(without_metadata, policy)
    print("without the metadata call, the tunnel shape is still the first signal: %sms"
          % q["first_alert_ms"])

    loose = Policy(allowlist=policy.allowlist, max_unique_subdomains=20)
    r = drill(log, loose)
    print("raise the tunnel threshold to 20 and the first signal moves to %sms (%s)"
          % (r["first_alert_ms"], r["alerts"][0]["reason"]))


if __name__ == "__main__":
    demo()
