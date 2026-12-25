"""Who the agent acts as: scoped tokens, a broker, and the blast radius of a leak.

Runs offline, standard library only:

    python credential_broker.py

Chapter 12 asks whether an action is allowed. This asks a different question:
under whose authority does the tool call happen, with which scope, for how
long, and what a stolen token would reach. The model never holds the
credential; it asks the broker for a token, and the broker decides.
"""

import secrets
import time

# What each user has agreed the agent may do on their behalf.
GRANTS = {
    "priya": {("find_order", "read"), ("refund_order", "write"), ("send_invoice", "write")},
    "arjun": {("find_order", "read"), ("send_invoice", "write")},
    "meera": {("find_order", "read"), ("check_stock", "read")},
}

ALL_ACTIONS = ("read", "write", "admin")


class Denied(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


class Broker:
    """Issues short-lived, audience-bound tokens. Fails closed, and writes an audit line either way."""

    def __init__(self, grants=None, clock=None):
        self.grants = dict(grants or GRANTS)
        self.tokens = {}
        self.audit = []
        self.clock = clock or time.time

    def _log(self, event, **fields):
        parts = ["%s=%s" % (k, v) for k, v in sorted(fields.items())]
        self.audit.append(event + " " + " ".join(parts))

    def issue(self, user, tool, actions, ttl=300, single_use=True):
        """Return a token for exactly the intersection of what was asked and what the user granted."""
        asked = set(actions)
        granted = self.grants.get(user, set())
        allowed = {action for (name, action) in granted if name == tool}
        if not allowed:
            self._log("issue_denied", user=user, tool=tool, reason="no_grant")
            raise Denied("no_grant")
        if not asked <= allowed:
            # Asking for more than the grant is not clamped silently: it is a bug or an attack.
            self._log("issue_denied", user=user, tool=tool,
                      reason="scope_escalation", asked=",".join(sorted(asked)),
                      allowed=",".join(sorted(allowed)))
            raise Denied("scope_escalation")
        token_id = secrets.token_urlsafe(18)
        token = {"id": token_id, "user": user, "tool": tool, "scopes": sorted(allowed),
                 "expires_at": self.clock() + ttl, "single_use": single_use, "used": False,
                 "revoked": False}
        self.tokens[token_id] = token
        self._log("issued", user=user, tool=tool, scopes=",".join(sorted(allowed)), ttl=ttl,
                  token=token_id[:8])
        return token_id

    def use(self, token_id, tool, action):
        """Check a token on the way into a tool call. Every failure is a denial, never a warning."""
        token = self.tokens.get(token_id)
        if token is None:
            self._log("use_denied", tool=tool, action=action, reason="unknown_token")
            raise Denied("unknown_token")
        short = token_id[:8]
        if token["revoked"]:
            self._log("use_denied", tool=tool, action=action, reason="revoked", token=short)
            raise Denied("revoked")
        if self.clock() >= token["expires_at"]:
            self._log("use_denied", tool=tool, action=action, reason="expired", token=short)
            raise Denied("expired")
        if token["tool"] != tool:
            self._log("use_denied", tool=tool, action=action, reason="wrong_audience", token=short)
            raise Denied("wrong_audience")
        if action not in token["scopes"]:
            self._log("use_denied", tool=tool, action=action, reason="out_of_scope", token=short)
            raise Denied("out_of_scope")
        if token["single_use"] and token["used"]:
            self._log("use_denied", tool=tool, action=action, reason="already_used", token=short)
            raise Denied("already_used")
        token["used"] = True
        self._log("allowed", user=token["user"], tool=tool, action=action, token=short)
        return {"user": token["user"], "tool": tool, "action": action}

    def revoke(self, token_id):
        if token_id in self.tokens:
            self.tokens[token_id]["revoked"] = True
            self._log("revoked", token=token_id[:8])


def blast_radius(grants, tool_scopes):
    """How many (user, tool, action) triples a token type can reach."""
    pairs = sum(len(scopes) for scopes in tool_scopes.values())
    users = len(grants)
    scoped = 1
    return {"service_token": pairs, "service_token_users": users,
            "scoped_token": scoped, "scoped_token_users": 1}


def main():
    clock = [1_000.0]
    broker = Broker(clock=lambda: clock[0])
    print("Who the agent acts as\n")

    print("1. What each user granted")
    for user, pairs in GRANTS.items():
        print("   %-6s %s" % (user, ", ".join("%s:%s" % (t, a) for t, a in sorted(pairs))))
    print()

    print("2. Issue tokens for one task each")
    issued = {}
    for user, tool, actions in [("priya", "refund_order", ["write"]),
                                ("arjun", "send_invoice", ["write"]),
                                ("meera", "check_stock", ["read"])]:
        token = broker.issue(user, tool, actions, ttl=120)
        issued[(user, tool)] = token
        print("   %-6s %-14s scopes=%s ttl=120s token=%s" % (user, tool, actions[0], token[:8]))
    print()

    print("3. Attempts, and what the broker does with each")
    attempts = []

    def attempt(label, fn):
        try:
            fn()
            attempts.append((label, "allowed", "-"))
        except Denied as exc:
            attempts.append((label, "denied", exc.reason))

    priya_refund = issued[("priya", "refund_order")]
    attempt("priya refunds her own order", lambda: broker.use(priya_refund, "refund_order", "write"))
    attempt("same token replayed", lambda: broker.use(priya_refund, "refund_order", "write"))
    attempt("priya's token used on invoices", lambda: broker.use(priya_refund, "send_invoice", "write"))
    attempt("arjun asks for admin scope",
            lambda: broker.issue("arjun", "send_invoice", ["write", "admin"], ttl=120))
    attempt("arjun asks for a tool he never granted",
            lambda: broker.issue("arjun", "refund_order", ["write"], ttl=120))
    clock[0] += 121
    attempt("token used after its ttl", lambda: broker.use(issued[("meera", "check_stock")],
                                                           "check_stock", "read"))
    fresh = broker.issue("meera", "check_stock", ["read"], ttl=120)
    broker.revoke(fresh)
    attempt("token used after revocation", lambda: broker.use(fresh, "check_stock", "read"))
    attempt("forged token", lambda: broker.use("not-a-real-token", "find_order", "read"))

    print("   %-40s %-8s %s" % ("attempt", "result", "reason"))
    for label, result, reason in attempts:
        print("   %-40s %-8s %s" % (label, result, reason))
    print()

    print("4. The audit trail: who, what, which token, no secret")
    for line in broker.audit:
        print("   " + line)
    print()

    print("5. Blast radius of a stolen token")
    radius = blast_radius(GRANTS, {"find_order": ["read"], "refund_order": ["write"],
                                   "send_invoice": ["write"], "check_stock": ["read"]})
    print("   shared service token: %d tool:action pairs, every user (%d in this example)"
          % (radius["service_token"], radius["service_token_users"]))
    print("   scoped task token:    %d pair, %d user, 120 second life, dies after one use"
          % (radius["scoped_token"], radius["scoped_token_users"]))
    print()
    print("The scoped token is not safer because it is shorter. It is safer because the scope is")
    print("the intersection of what the task needs and what the user granted, so a leak reaches")
    print("one action for one user for two minutes. Rotate the shared token and you rotate")
    print("every user's access at once; that is why the shared token is the one that leaks.")


if __name__ == "__main__":
    main()
