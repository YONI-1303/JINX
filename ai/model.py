import json
import urllib.request

from ai.context import get_recent_messages


MODEL = "tinyllama"

OLLAMA_URL = (
    "http://localhost:11434/api/chat"
)


SYSTEM_PROMPT = """
You are JINX, a local AI assistant.

You are running locally through Ollama.

You should:
- answer clearly
- be concise
- use conversation context when relevant
- never invent system information
- never invent tool results
- never invent memories
- preserve paths, IP addresses and numbers
exactly when they appear in provided data

You may be given:
1. recent conversation messages
2. results from JINX tools
3. information from JINX agent state

Use those things as factual context.
"""


def ask_model(
    prompt,
    extra_context=None
):

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    recent = get_recent_messages(
        limit=10
    )

    for message in recent:

        role = message.get(
            "role",
            "user"
        )

        if role not in {
            "user",
            "assistant"
        }:

            continue

        messages.append({
            "role": role,
            "content": message.get(
                "content",
                ""
            )
        })


    if extra_context:

        messages.append({
            "role": "system",
            "content": (
                "Additional JINX context:\n"
                f"{extra_context}"
            )
        })


    messages.append({
        "role": "user",
        "content": prompt
    })


    data = {
        "model": MODEL,
        "messages": messages,
        "stream": False
    }


    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(
            data
        ).encode("utf-8"),
        headers={
            "Content-Type":
            "application/json"
        }
    )


    try:

        with urllib.request.urlopen(
            request,
            timeout=120
        ) as response:

            result = json.loads(
                response
                .read()
                .decode("utf-8")
            )

        return result[
            "message"
        ][
            "content"
        ]


    except Exception as e:

        return (
            f"[!] Ollama error: {e}"
        )
