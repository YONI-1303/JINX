import json
import os


MEMORY_FILE = os.path.expanduser(
    "~/jinx/memory/memory.json"
)


def load_memory():
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if "memories" not in data:
            data["memories"] = []

        return data["memories"]

    except FileNotFoundError:
        return []

    except json.JSONDecodeError:
        return []

    except Exception:
        return []


def save_memory(memories):
    os.makedirs(
        os.path.dirname(MEMORY_FILE),
        exist_ok=True
    )

    with open(
        MEMORY_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            {
                "memories": memories
            },
            file,
            indent=4
        )


def add_memory(memory):
    memories = load_memory()

    memory = memory.strip()

    if not memory:
        return False

    if memory not in memories:
        memories.append(memory)
        save_memory(memories)
        return True

    return False


def get_memories():
    return load_memory()


def clear_memories():
    save_memory([])
