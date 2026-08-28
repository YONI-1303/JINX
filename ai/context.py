import json
import os
from datetime import datetime


CONTEXT_FILE = os.path.expanduser(
    "~/jinx/memory/conversation.json"
)

MAX_MESSAGES = 20
MAX_MESSAGE_LENGTH = 4000


def _ensure_file():

    os.makedirs(
        os.path.dirname(CONTEXT_FILE),
        exist_ok=True
    )

    if not os.path.exists(CONTEXT_FILE):

        with open(
            CONTEXT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                {
                    "messages": [],
                    "state": {}
                },
                file,
                indent=4
            )


def load_context():

    _ensure_file()

    try:

        with open(
            CONTEXT_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if "messages" not in data:
            data["messages"] = []

        if "state" not in data:
            data["state"] = {}

        return data

    except (
        json.JSONDecodeError,
        OSError
    ):

        return {
            "messages": [],
            "state": {}
        }


def save_context(data):

    _ensure_file()

    with open(
        CONTEXT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


def add_message(role, content):

    data = load_context()

    content = str(content)

    if len(content) > MAX_MESSAGE_LENGTH:

        content = content[
            :MAX_MESSAGE_LENGTH
        ]

    data["messages"].append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    })

    data["messages"] = data["messages"][
        -MAX_MESSAGES:
    ]

    save_context(data)


def get_messages():

    data = load_context()

    return data.get(
        "messages",
        []
    )


def get_recent_messages(limit=10):

    messages = get_messages()

    return messages[-limit:]


def set_state(key, value):

    data = load_context()

    data["state"][key] = value

    save_context(data)


def get_state(key, default=None):

    data = load_context()

    return data.get(
        "state",
        {}
    ).get(
        key,
        default
    )


def get_all_state():

    data = load_context()

    return data.get(
        "state",
        {}
    )


def clear_state():

    data = load_context()

    data["state"] = {}

    save_context(data)


def clear_context():

    save_context({
        "messages": [],
        "state": {}
    })
