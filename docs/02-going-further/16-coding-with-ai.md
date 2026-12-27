# 16. Coding with AI

The place most developers actually use AI is writing code. It comes in three shapes, and picking the right one matters more than any prompting trick. This chapter is about working with these tools without shipping code you cannot defend.

## The three shapes

- **Autocomplete**: suggests the next few lines as you type. Fast, cheap, always on. Best for boilerplate and patterns you know well enough to judge at a glance.
- **Chat**: you paste code or describe a problem, and it answers with code or an explanation. Best for learning a new library, debugging one function, and "how do I do X in this framework" questions.
- **Coding agents**: you give a goal; the agent reads files, edits them, runs commands and tests, and loops. It is chapter 4's agent loop pointed at your repository. Best for well-scoped tasks: add a field end to end, write tests for a module, migrate a call site.

The shapes trade control for speed. Autocomplete rarely surprises you because you accept one line at a time. An agent can change fifteen files while you watch less closely. Match the shape to how much review you are willing to do.

## Context is the whole game

A coding assistant only knows what you show it. It does not remember your last session, and it has not read your repo unless the tool read it for you. So:

- **Point it at the right files.** "Fix the bug" fails; "fix the off-by-one in pagination.py, here is the failing test" works.
- **Paste errors in full**: the whole stack trace, not your summary of it.
- **Write your conventions down once.** Most agent tools read a repo-level instructions file (often called AGENTS.md). One short file with your stack, naming rules and test command beats repeating yourself every session.
- **Keep the task small.** One change per session. A model that is right 90 percent of the time per step is right about 60 percent of the time over five steps, and you are the one debugging the result.

## You own what you commit

AI-written code fails in a specific way: it is plausible. It compiles, it reads fluently, and it can still be wrong. The common failure modes:

- **Invented APIs**: functions and options that sound right for the library but do not exist, especially for libraries that moved fast after the model's knowledge cutoff (chapter 1).
- **Quiet behavior changes**: it rewrites a function and drops an edge case the original handled, like empty input or a timezone.
- **Insecure defaults**: SQL built by string concatenation, a disabled certificate check, a secret pasted into the code.
- **Overengineering**: five abstractions where one function would do, which you now have to maintain.

So review it the way you would review a junior colleague's pull request: read every line, run it, and be extra suspicious of the parts that look the most polished. `examples/02-going-further/diff_review.py` turns this chapter's checklist into a small tool that flags risky diffs: deleted tests, new dependencies, secret-looking strings, leftover debug prints and changes too big to review well.

## Tests are the safety net

Chapter 5's eval idea has a concrete form here: your test suite. It is the difference between "the AI broke something somewhere" and "the AI broke exactly this".

- **Have tests before you let an agent loose.** Without them, review is your only net, and review misses things.
- **Ask the agent to write tests for its own change, then check those tests.** A test that always passes proves nothing.
- **Run the whole suite, not the one file it touched.** Quiet behavior changes show up in distant tests.

## When not to use it

- **Code you cannot review.** If you cannot tell whether the output is right, you did not save time; you took out a loan.
- **Secrets and private data.** Check what the tool sends off your machine before pasting in production code, keys or customer data (chapter 10's key habits).
- **Learning.** Using an assistant for the code you are supposed to be learning to write is borrowing against your own interviews.

Used well, these tools take the typing, not the thinking. The design, the edge cases and the responsibility stay with you.

## Key takeaways

- Autocomplete, chat and agents trade control for speed. Pick per task.
- The assistant only knows what you show it: the right files, full errors, written conventions, small tasks.
- AI code fails plausibly. Review every line and distrust the polished parts.
- Tests before agents, tests for the change, and run the whole suite.
- Skip it for code you cannot review, secrets you should not share, and the skills you are still building.
