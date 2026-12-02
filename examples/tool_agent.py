"""Minimal tool-calling agent loop, no frameworks. (Chapter 4)

Shows: function-calling schemas, the think-act-observe loop, step limits.
The model decides which tool to call; your code runs the tool and feeds
the result back.

Run:
    pip install -r requirements.txt
    export OPENAI_API_KEY="your-key-here"
    export OPENAI_MODEL="a-current-chat-model"
    python tool_agent.py
"""

import ast
import json
import os
from datetime import datetime, timezone

from openai import OpenAI

client = OpenAI()  # reads OPENAI_API_KEY from the environment

# Set OPENAI_MODEL to a chat model your account can use; model availability changes
# over time, so check platform.openai.com/docs/models for what is live.
MODEL = os.environ.get("OPENAI_MODEL")
if not MODEL:
    raise SystemExit("Set OPENAI_MODEL first, e.g. export OPENAI_MODEL=<a current chat model>")


# --- Tools the agent may call ---

def get_current_time():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def calculate(expression):
    """Evaluate a +-*/ arithmetic expression. Anything else is rejected."""
    allowed = (
        ast.Expression, ast.BinOp, ast.UnaryOp,
        ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.UAdd,
        ast.Constant,
    )
    tree = ast.parse(expression, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError(f"disallowed syntax: {type(node).__name__}")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, float)):
            raise ValueError("numbers only")
    return str(eval(compile(tree, "<calc>", "eval")))


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time in UTC.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate an arithmetic expression with +, -, *, / and parentheses. Use it for any math.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The expression to evaluate, e.g. (12 * 8) + 5",
                    },
                },
                "required": ["expression"],
            },
        },
    },
]

FUNCTIONS = {"get_current_time": get_current_time, "calculate": calculate}


def run_tool(name, arguments):
    """Execute one tool call from the model. Never trust the arguments blindly."""
    fn = FUNCTIONS.get(name)
    if fn is None:
        return f"error: unknown tool {name}"
    try:
        return fn(**arguments)
    except Exception as exc:
        # Tell the agent clearly that the tool failed; see chapter 4.
        return f"error: {exc}"


def agent_loop(question, max_steps=6):
    """Think-act-observe until the model answers or the step limit hits."""
    messages = [{"role": "user", "content": question}]
    for _ in range(max_steps):
        response = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS)
        message = response.choices[0].message
        messages.append(message)
        if not message.tool_calls:
            return message.content
        for call in message.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            result = run_tool(call.function.name, args)
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result),
            })
    return "Stopped: step limit reached. Widen max_steps or narrow the task."


if __name__ == "__main__":
    answer = agent_loop("What time is it now, and how many seconds are in 3.5 days?")
    print("Answer:")
    print(answer)
