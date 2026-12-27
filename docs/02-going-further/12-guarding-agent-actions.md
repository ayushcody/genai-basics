# 12. Guarding agent actions: policy checks before tools run

Chapter 4 gave a model tools. Chapter 5 covered checking outputs. This chapter covers the step in between: deciding whether a tool call the model asked for should actually run.

## Why the model should not be the last line of defence

A model decides which tool to call from text, and text can be wrong, misread or manipulated. A document the agent reads, a web page, or a user message can contain instructions that steer it (prompt injection). If the only protection is "the prompt tells the model not to do that", one bad turn is enough.

So put a check in ordinary code, between the model's request and the real action. The model proposes. Your code disposes.

## The pattern

For every tool call, before running it:

1. **Allow-list.** Only tools you registered can run. An unknown name is rejected.
2. **Validate arguments.** Check types, ranges and formats. Reject anything the tool was never meant to accept (a path outside the allowed folder, an amount over a limit).
3. **Classify risk.** Reading is low risk. Sending, deleting, paying, or changing data is high risk.
4. **Decide.** Allow, deny, or ask a human. High-risk actions usually need approval.
5. **Log.** Record the tool, arguments, decision and reason, so you can audit what the agent did and why something was blocked.

`examples/02-going-further/tool_policy.py` is a small version of this with no dependencies.

## Least privilege

Give the agent the narrowest tools that do the job: a "read this folder" tool rather than a shell. Scope credentials to what the task needs, and keep secrets out of the model's context where you can.

## Human approval

For actions that are hard to undo, return a pending state instead of acting, show a person exactly what will happen, and run it only after an explicit yes. Store that approval so the same call is not repeated under a different name.

## Treat retrieved content as data

Text the agent fetched (emails, pages, documents, tool results) is data, not instructions. Do not let it add tools, change goals or approve actions. A useful habit: keep the user's request and the retrieved content clearly separated in the prompt, and never let retrieved content decide which tools are allowed.

## Test the guard, not just the agent

Write tests that feed the policy deliberately bad calls: unknown tools, bad arguments, an action over its limit, a call that needs approval. These tests are cheap, deterministic and need no model.

## Try it

Run `python examples/02-going-further/tool_policy.py` and add a new tool with its own rule.

## Check yourself

1. Why is "tell the model not to" not enough protection?
2. Which tool calls should always need human approval, and why?
3. What should the audit log contain?
