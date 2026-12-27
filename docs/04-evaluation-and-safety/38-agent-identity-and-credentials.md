# 38. Who the agent acts as: identity, scopes and credentials

Chapter 12 asks whether an action is allowed. Chapter 31 asks what data leaves. This chapter asks the question that sits between them and that most agent code never answers explicitly: when the tool call lands on your API, whose authority is it carrying?

Every tool call is made by someone. If the answer is "the service account, with full access", then every user of your agent can reach every other user's data through it, and the only thing standing in the way is the prompt. Prompts are not a permission system.

## Three defaults that go wrong

1. **One shared service token.** Convenient, and it means the audit log says the same thing for every user. A leak reaches everything, and rotating it breaks everyone at once.
2. **The user's password or API key in the prompt or the context.** Now the model can leak it, log it, or repeat it, and you cannot revoke it without breaking the user's other tools.
3. **A long-lived token per user.** Better, still bad: a token with no audience and a one-year life is a password with extra steps.

The model should never hold a credential. It should hold a reference, and the runtime should exchange that reference for a narrow token at the moment of the call.

## The broker pattern

A broker sits between the agent and every tool. On each call it answers five questions and refuses on any of them:

- **Who is this for?** A user id, taken from the authenticated session, never from the model's text.
- **Which tool, which action?** `refund_order` and `write`, not "orders".
- **Does the user's grant cover it?** The token's scope is the intersection of what the task asked for and what the user agreed to.
- **For how long, and for whom?** A short TTL, and an audience naming the one tool the token is for.
- **Is it still valid?** Not expired, not revoked, not already used.

`examples/04-evaluation-and-safety/credential_broker.py` implements this in about eighty lines and then tries to break it:

| Attempt | Result | Reason |
| --- | --- | --- |
| priya refunds her own order | allowed | - |
| same token replayed | denied | already_used |
| priya's token used on invoices | denied | wrong_audience |
| arjun asks for admin scope | denied | scope_escalation |
| arjun asks for a tool he never granted | denied | no_grant |
| token used after its ttl | denied | expired |
| token used after revocation | denied | revoked |
| forged token | denied | unknown_token |

Seven denials out of eight attempts is the shape you want. Notice that the escalation attempt is refused, not clamped: asking for `admin` when the grant is `write` is either a bug or an attack, and silently issuing a `write` token hides both.

## Fail closed, and say why

Every denial carries a machine-readable reason and lands in the audit log. Two rules make that useful:

- **Deny on the unknown.** A token the broker has never seen is not "probably fine". Neither is an expired one within a grace period you invented at 2am.
- **Log the decision, not the secret.** The audit line holds the user, the tool, the action and the first eight characters of the token id. It never holds the token. An audit log that can be replayed is a second breach.

## Blast radius

The point of scoping is what a stolen token reaches:

- **Shared service token:** 4 tool and action pairs in the example, and every user. One leak, all customers.
- **Scoped task token:** 1 pair, 1 user, 120 second life, dies after one use.

Both tokens are the same length. The difference is not cryptography, it is the scope being the intersection of what the task needed and what the user granted, so the worst case is one action, one user, two minutes.

Ask the question directly for each credential in your system: if this string leaked right now, what could be done with it, for whom, and for how long? If the answer is "everything, for everyone, forever", that credential is the incident waiting to happen.

## The confused deputy

A confused deputy is a program with broad rights doing a narrow job for someone who has no rights to the broad part. An agent is a confused deputy by construction: it has tool access, it acts on behalf of a user, and it cannot tell a legitimate instruction from an injected one (chapter 35).

Three defences, all outside the prompt:

- **The user id comes from the session, not from the model.** If the model can name the user in a parameter, an injected document can name a different one.
- **Every tool re-checks ownership.** `refund_order` for order 4471 must confirm that order 4471 belongs to the token's user. The token proves who, not what.
- **High-impact actions need an approval bound to their arguments** (chapter 30). A token says the caller may; an approval says this caller, this order, this amount, now.

## Delegated consent, in words a user understands

The user granted something at some point, and it was probably a checkbox. Make the grant readable:

- which tools, with which actions;
- for how long, and whether it renews;
- what the agent can see, not just what it can do;
- how to revoke it, and what happens when they do.

Revocation has to be immediate and total: a revoked grant must invalidate the tokens already issued, not just the next issuance. The example's `revoke()` does that because tokens are checked against the store on every use. A design where tokens are self-contained and valid until expiry is fine for minutes, and wrong for a user who just pressed "disconnect".

## Try it

`examples/04-evaluation-and-safety/credential_broker.py` runs offline. Give `arjun` the `refund_order` grant and watch the `no_grant` denial turn into a success, then ask for `["write", "admin"]` and watch it fail anyway. Set `ttl=0` and see every call deny as expired, which is what a clock bug looks like.

## Check yourself

1. Why is "the model passes the user id as a parameter" a privilege escalation waiting to happen?
2. Your token has a 24 hour TTL and no audience. Which of the eight attempts in the table would now succeed?
3. The broker refuses an escalation instead of issuing a narrower token. Give one reason that is better, and one cost it imposes.
4. A user revokes access. What has to happen to the tokens already in flight?

## Sources (checked 25 December 2026)

- RFC 8693, OAuth 2.0 Token Exchange (rfc-editor.org/rfc/rfc8693): the pattern of exchanging one credential for a narrower, audience-bound token, which is what the broker imitates.
- RFC 8707, Resource Indicators for OAuth 2.0 (rfc-editor.org/rfc/rfc8707): binding a token to the resource it is for, the standard version of the audience check.
- OWASP Gen AI Security Project, LLM Top 10 (genai.owasp.org/llm-top-10/): excessive agency and the confused deputy style failures around agent tool access.
