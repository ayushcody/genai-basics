"""Structured output: reliable JSON instead of free text. (Chapter 2)

Shows: JSON schema responses, parsing and validation. When a program
consumes the model's answer, ask for a schema, not prose.

Run:
    pip install -r requirements.txt
    export OPENAI_API_KEY="your-key-here"
    export OPENAI_MODEL="a-current-chat-model"
    python structured_output.py
"""

import json
import os

from openai import OpenAI

client = OpenAI()

# Set OPENAI_MODEL to a chat model your account can use; model availability changes
# over time, so check platform.openai.com/docs/models for what is live.
MODEL = os.environ.get("OPENAI_MODEL")
if not MODEL:
    raise SystemExit("Set OPENAI_MODEL first, e.g. export OPENAI_MODEL=<a current chat model>")

CONTACT_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "contact_extraction",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "name": {"type": ["string", "null"]},
                "email": {"type": ["string", "null"]},
                "phone": {"type": ["string", "null"]},
                "company": {"type": ["string", "null"]},
            },
            "required": ["name", "email", "phone", "company"],
            "additionalProperties": False,
        },
    },
}


def extract_contact(text):
    """Pull contact details out of free text and return them as a dict."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "Extract the person's contact details. Use null for anything not stated.",
            },
            {"role": "user", "content": text},
        ],
        response_format=CONTACT_SCHEMA,
    )
    return json.loads(response.choices[0].message.content)


if __name__ == "__main__":
    sample = (
        "Reach out to Priya Nair from Kestrel Analytics, "
        "priya.nair@kestrel.example, +91 98220 12345."
    )
    contact = extract_contact(sample)
    print(json.dumps(contact, indent=2))
    # Your code now gets fields it can rely on, not prose to re-parse:
    assert contact["name"] is not None
