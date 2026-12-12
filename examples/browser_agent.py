"""A computer-use style agent loop against a fake page (chapter 21).

Runs offline. The page is a small state machine and the planner is scripted, so
the harness is the point: re-observe after every action, refuse references from
an old observation, gate the irreversible step on a human, and check the claim
against state instead of trusting the page.

    python browser_agent.py
"""

IRREVERSIBLE = {"Place order"}


class Shop:
    """A storefront standing in for a real page."""

    def __init__(self):
        self.page = "catalog"
        self.quantity = 1
        self.cart = 0
        self.ordered = False
        self.version = 0

    def observe(self):
        self.version += 1
        if self.page == "catalog":
            nodes = [
                {"ref": "n1", "role": "heading", "name": "Cotton shirt"},
                {"ref": "n2", "role": "spinbutton", "name": "Quantity", "value": self.quantity},
                {"ref": "n3", "role": "button", "name": "Add to cart"},
                {"ref": "n4", "role": "link", "name": "Cart (%d)" % self.cart},
            ]
        elif self.page == "cart":
            nodes = [
                {"ref": "n5", "role": "text", "name": "Cart: %d item(s)" % self.cart},
                {"ref": "n6", "role": "button", "name": "Place order"},
                {"ref": "n7", "role": "button", "name": "Continue shopping"},
            ]
        else:
            nodes = [{"ref": "n8", "role": "heading", "name": "Order placed"}]
        return {"version": self.version, "page": self.page, "nodes": nodes}

    def act(self, action):
        """Apply one action. Returns an error string, or None."""
        kind = action["action"]
        if kind == "type":
            if action.get("ref") != "n2":
                return "no field at %s" % action.get("ref")
            try:
                self.quantity = max(1, int(action.get("text", "1")))
            except ValueError:
                return "quantity must be a number"
            return None
        if kind == "click":
            ref = action.get("ref")
            if ref == "n3":
                self.cart += self.quantity
                return None
            if ref == "n4":
                self.page = "cart"
                return None
            if ref == "n6":
                self.ordered = True
                self.page = "done"
                return None
            if ref == "n7":
                self.page = "catalog"
                return None
            return "nothing to click at %s" % ref
        return "unsupported action %r" % kind


class Policy:
    """Chapter 12's checks, applied to a computer-use loop."""

    def __init__(self, approved=None):
        self.approved = set(approved or [])

    def check(self, action, observation):
        refs = {n["ref"]: n for n in observation["nodes"]}
        if action["action"] in ("click", "type") and action.get("ref") not in refs:
            return ("deny", "stale ref %s: re-observe and use a current one" % action.get("ref"))
        if action["action"] == "click":
            name = refs[action["ref"]]["name"]
            if name in IRREVERSIBLE and name not in self.approved:
                return ("ask", "run '%s'?" % name)
        return ("allow", "")


def verify(app, goal):
    """Check state, not the page's word for it."""
    if goal.get("cart") is not None and app.cart != goal["cart"]:
        return False, "cart holds %d, goal was %d" % (app.cart, goal["cart"])
    if goal.get("ordered") is not None and app.ordered != goal["ordered"]:
        return False, "ordered is %s, goal was %s" % (app.ordered, goal["ordered"])
    return True, ""


def run(goal, app, planner, policy, max_steps=10):
    history = []
    for step in range(1, max_steps + 1):
        observation = app.observe()
        action = planner(goal, observation, history)
        if action is None:
            return {"status": "stuck", "steps": step - 1, "history": history}
        if action["action"] == "ask_user":
            return {"status": "needs_user", "question": action["question"],
                    "steps": step - 1, "history": history}
        if action["action"] == "finish":
            ok, why = verify(app, goal)
            if ok:
                return {"status": "done", "steps": step - 1, "history": history}
            history.append({"error": "claim rejected: " + why})
            continue
        verdict, detail = policy.check(action, observation)
        if verdict == "deny":
            history.append({"error": detail})
            continue
        if verdict == "ask":
            return {"status": "needs_approval", "question": detail,
                    "steps": step - 1, "history": history}
        error = app.act(action)
        history.append({"error": error} if error else dict(action))
    return {"status": "step_limit", "steps": max_steps, "history": history}


def scripted(actions):
    """A planner that walks a fixed list. A model picks these actions instead."""
    queue = list(actions)

    def plan(goal, observation, history):
        return queue.pop(0) if queue else {"action": "finish"}
    return plan


def report(label, result):
    print(label)
    for i, h in enumerate(result["history"], 1):
        if "error" in h:
            line = "blocked: " + h["error"]
        else:
            line = " ".join("%s=%s" % (k, v) for k, v in h.items())
        print("   %2d. %s" % (i, line))
    tail = " | " + result["question"] if result.get("question") else ""
    print("   -> %s%s (after %d steps)" % (result["status"], tail, result["steps"]))
    print()


def demo():
    goal = {"cart": 2, "ordered": True}
    order = [
        {"action": "type", "ref": "n2", "text": "2"},
        {"action": "click", "ref": "n3"},
        {"action": "click", "ref": "n4"},
        {"action": "click", "ref": "n6"},
    ]

    report("1. A page reference from an old observation",
           run(goal, Shop(), scripted([{"action": "click", "ref": "n6"}] + order),
               Policy(approved={"Place order"})))

    report("2. The irreversible step stops for a human",
           run(goal, Shop(), scripted(order), Policy()))

    report("3. Same run, after the human says yes",
           run(goal, Shop(), scripted(order), Policy(approved={"Place order"})))

    optimistic = scripted([{"action": "finish"}] + order)
    report("4. A finish that is not true yet",
           run(goal, Shop(), optimistic, Policy(approved={"Place order"})))

    report("5. Hidden state the page cannot show",
           run(goal, Shop(), scripted([{"action": "ask_user",
                                        "question": "Which size, S, M or L?"}]),
               Policy()))

    report("6. No verification step, and it runs out of steps",
           run({"cart": 5, "ordered": True}, Shop(), scripted(order),
               Policy(approved={"Place order"}), max_steps=4))


if __name__ == "__main__":
    demo()
