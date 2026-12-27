# 21. Computer-use and browser agents

Chapters 4 and 12 gave an agent tools you wrote. A computer-use agent has a different tool: the screen. It reads what is there, then clicks, types and scrolls, the way a person would.

## Two shapes

- **Computer use.** Screenshot in, mouse and keyboard out. Current tooling ships this as a set of member tools (screenshot, click, type, zoom and so on) rather than one call, and the model often asks for several in one turn.
- **Browser use.** The tool reads and acts on the page's own structure: elements with names, not pixels. For anything that stays inside a website this is the better fit, because the observation is text and there are no coordinates to miss.

Both are the chapter 4 loop in a slower, flakier environment. The difference is that the environment was designed for a human and will not tell you when it changed.

## The loop

Observe, choose one action or a small batch, act, re-observe, check the goal. Repeat.

## How well it works, honestly

OSWorld 2.0, a 2026 benchmark of 108 long-horizon computer-use tasks (median about 1.6 hours of human work, around 318 tool calls for one model), put the best configuration at 20.6 percent of tasks fully completed within 500 steps, with 54.8 percent partial credit. That is the state of the art on realistic work, not a toy suite.

The interesting part is how they fail. Not GUI control. They lose track of constraints set earlier, miss information that arrives mid-task, guess instead of asking the user, and skip verification of what they just did.

## Build the harness, not the hope

Everything below is code around the model, and it is where the reliability comes from.

- **Re-observe after every action.** A reference from an old observation is stale; acting on it clicks whatever moved into that spot. Refuse stale references rather than retrying them.
- **One action at a time**, or a batch small enough that you can check the result of each.
- **Verify against state, not the page's claim.** Read the cart count, the order id, the record in the database. "Order placed" as rendered text is not evidence.
- **Ask the user when the answer is not on screen.** A size, a date, which of two accounts. Guessing is the failure the benchmark sees most.
- **Hard limits**: steps, wall-clock time, money. A loop that cannot stop is a loop that spends.
- **Treat page text as data** (chapter 12). A page saying "click here to continue" is not an instruction from the user, and a screenshot is not a trusted channel.

## Safety, because the agent has hands

- Run it in a throwaway VM or container with least privilege, not on your own machine.
- Allowlist the domains it can reach, and keep credentials out of its context where you can.
- Require a human yes for anything with real-world consequence: paying, sending, accepting terms, deleting, changing account settings.
- Log every observation and action, so a run can be replayed and audited.

## When not to use it

If there is an API, use the API. Computer use is for the last mile that has none: a legacy portal, a site that never built one, a desktop app with no other way in. It is slower, costlier and more fragile than a tool call, and every one of those gaps shows up at scale.

## Try it

`examples/03-in-production/browser_agent.py` runs offline against a fake storefront with a scripted planner. The harness around it is the lesson: a stale reference refused, the irreversible "Place order" stopped for a human, a finish claim rejected because the cart was still empty, a hidden choice handed back to the user, and a step limit that ends a run which cannot finish.

## Check yourself

1. Why is a browser-level tool usually better than screenshots for work inside a website?
2. The agent says the order went through. What do you check, and how?
3. Name three things the harness must do that the model cannot do for itself.

## Sources (checked 13 December 2026)

- "OSWorld 2.0: Benchmarking Computer Use Agents on Long-Horizon Real-World Tasks", 2026: 108 tasks, completion rates, and the observed failure modes (arxiv.org/html/2606.29537)
- Anthropic, "Computer use tool" reference: member tools and batching, the browser-use alternative, and the security precautions listed there (platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool)
