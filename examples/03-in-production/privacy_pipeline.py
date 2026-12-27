"""What leaves your app, what stays, and what you delete.

Runs offline, no dependencies:

    python privacy_pipeline.py

Three habits cover most of the work. Send placeholders instead of identifiers,
and put the real values back on the way out. Send only the fields the task
needs, from an allowlist rather than a blocklist. Keep the content out of your
logs and delete what you no longer need on a schedule you can show someone.
"""

import hashlib
import json
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")


def luhn_ok(digits):
    """A card number passes Luhn. A random 16-digit order id usually does not."""
    total = 0
    for i, char in enumerate(reversed(digits)):
        value = int(char)
        if i % 2:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return digits != "" and total % 10 == 0


class Vault:
    """Placeholder to real value, one placeholder per distinct value."""

    def __init__(self):
        self.map = {}
        self.counts = {"EMAIL": 0, "PHONE": 0, "CARD": 0}

    def token(self, kind, value):
        for token, original in self.map.items():
            if original == value:
                return token
        self.counts[kind] += 1
        token = "<%s_%d>" % (kind, self.counts[kind])
        self.map[token] = value
        return token


def redact(text, vault=None):
    """Replace identifiers with placeholders. Cards first, so their digits are gone."""
    vault = vault or Vault()

    def card(match):
        digits = re.sub(r"\D", "", match.group(0))
        return vault.token("CARD", match.group(0)) if luhn_ok(digits) else match.group(0)

    text = CARD.sub(card, text)
    text = EMAIL.sub(lambda m: vault.token("EMAIL", m.group(0)), text)
    text = PHONE.sub(lambda m: vault.token("PHONE", m.group(0)), text)
    return text, vault


def restore(text, vault):
    for token, original in vault.map.items():
        text = text.replace(token, original)
    return text


def project(payload, allowlist):
    """Keep the fields the task needs. Everything else is dropped, and counted."""
    kept = {k: v for k, v in payload.items() if k in allowlist}
    dropped = sorted(k for k in payload if k not in allowlist)
    return kept, dropped


class Retention:
    """Records with an age, and a purge you can run and show."""

    def __init__(self):
        self.rows = []

    def add(self, record, now, kind="content"):
        self.rows.append({"kind": kind, "record": record, "stored_at": now})

    def purge(self, now, days=30, kind="content"):
        cutoff = now - days * 86400
        keep, removed = [], 0
        for row in self.rows:
            if row["kind"] == kind and row["stored_at"] < cutoff:
                removed += 1
            else:
                keep.append(row)
        self.rows = keep
        return removed

    def stats(self):
        out = {}
        for row in self.rows:
            out[row["kind"]] = out.get(row["kind"], 0) + 1
        return out


def log_event(store, action, content, now):
    """Log the shape of the work, never the content. Hash it if you need to match."""
    event = {
        "at": now,
        "action": action,
        "chars": len(content),
        "content_sha1": hashlib.sha1(content.encode()).hexdigest()[:12],
        "pii_redacted": sum(1 for m in EMAIL.findall(content)) + sum(1 for m in PHONE.findall(content)),
    }
    store.append(event)
    return event


TICKET = ("Customer Priya Nair (priya.nair@example.com, +91 98765 43210) says her card "
          "4111 1111 1111 1111 was charged twice for order 8891. Refund requested.")

ALLOWED = ["ticket_text", "order_id"]


def demo():
    print("Redact before the model sees it")
    redacted, vault = redact(TICKET)
    print("  sent:", redacted)
    print("  placeholders:", sorted(vault.map))
    print("  the card is gone because it passes Luhn; the order id stays because it does not")
    print()

    print("Restore on the way back")
    reply = "Refund of the duplicate charge on <CARD_1> is queued. We will write to <EMAIL_1>."
    print("  model said:", reply)
    print("  user sees:", restore(reply, vault))
    print()

    print("Send only the fields the task needs")
    payload = {"ticket_text": redacted, "order_id": "8891", "customer_name": "Priya Nair",
               "account_tier": "gold", "internal_note": "escalated last week"}
    kept, dropped = project(payload, ALLOWED)
    print("  kept:", sorted(kept))
    print("  dropped:", dropped)
    print()

    print("Log the shape, not the content")
    events = []
    event = log_event(events, "refund_requested", TICKET, now=1_000_000)
    print("  log line:", json.dumps(event))
    print("  contains the email:", "priya.nair@example.com" in json.dumps(events))
    print()

    print("Delete on a schedule")
    store = Retention()
    day = 86400
    store.add({"ticket": "old"}, now=1_000_000)
    store.add({"ticket": "new"}, now=1_000_000 + 20 * day)
    store.add({"action": "refund"}, now=1_000_000, kind="audit")
    removed = store.purge(now=1_000_000 + 45 * day, days=30)
    print("  purged:", removed, "rows")
    print("  left:", store.stats())
    print("  the audit row stays: it records that a refund happened, not who asked")
    print()
    print("One more thing worth knowing: a provider's retention is not your retention.")
    print("Check whether your tier trains on your data and how long it keeps requests.")


if __name__ == "__main__":
    demo()
