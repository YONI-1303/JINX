#!/usr/bin/env python3

import json
import os
import shlex

from ai.model import ask_model

from ai.context import (
    add_message,
    get_recent_messages,
    set_state,
    get_state,
    get_all_state,
    clear_state,
    clear_context
)

from ai.planner import (
    create_plan,
    plan_description
)

from tools.toolbox import run_tool

from memory.memory_manager import (
    add_memory,
    get_memories,
    clear_memories
)


BANNER = r"""
     ██╗██╗███╗   ██╗██╗  ██╗
     ██║██║████╗  ██║╚██╗██╔╝
     ██║██║██╔██╗ ██║ ╚███╔╝
██   ██║██║██║╚██╗██║ ██╔██╗
╚█████╔╝██║██║ ╚████║██╔╝ ██╗
 ╚════╝ ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝

            Local AI Assistant
"""


def show_help():

    print("""
JINX COMMANDS
────────────────────────────────────────

SYSTEM

system
resources
uptime
processes
services


FILES

disk
hash <file>
files [path]
python
read <file>
search <path> <text>


NETWORK

network


WEB

web search <query>
web fetch <url>


CYBERSECURITY

dns <host>
ports <private-IP>
headers <URL>
listeners


PLANNING

investigate my machine
check my system
system health
security audit
investigate <private-IP>


MEMORY

memory
remember <text>
forget all


CONTEXT

history
state
clear context
clear state


OTHER

clear
help
exit

────────────────────────────────────────
""")


def detect_tool(command):

    text = command.lower().strip()


    # =========================================================
    # WEB
    # =========================================================

    if text.startswith(
        "web search "
    ):

        query = command[
            len("web search "):
        ].strip()

        if query:

            return "web_search", query

        return None, None


    if text.startswith(
        "web fetch "
    ):

        url = command[
            len("web fetch "):
        ].strip()

        return "web_fetch", url


    if text.startswith(
        "fetch "
    ):

        url = command[
            len("fetch "):
        ].strip()

        return "web_fetch", url


    # =========================================================
    # DNS
    # =========================================================

    if (
        text.startswith("dns ")
        or text.startswith("resolve ")
        or text.startswith("lookup ")
    ):

        parts = command.split(
            maxsplit=1
        )

        if len(parts) == 2:

            return (
                "dns",
                parts[1].strip()
            )

        return "dns", None


    # =========================================================
    # PORT SCAN
    # =========================================================

    if (
        text.startswith("ports ")
        or text.startswith("scan ")
        or "port scan" in text
    ):

        parts = command.split(
            maxsplit=1
        )

        if len(parts) == 2:

            target = parts[1].strip()

            if not (
                target.startswith(
                    "http://"
                )
                or target.startswith(
                    "https://"
                )
            ):

                return (
                    "port_scan",
                    target
                )

        return "port_scan", None


    # =========================================================
    # URL INSPECTION
    # =========================================================

    if (
        text.startswith("headers ")
        or text.startswith("inspect ")
    ):

        parts = command.split(
            maxsplit=1
        )

        if len(parts) == 2:

            value = parts[1].strip()

            if (
                value.startswith(
                    "http://"
                )
                or value.startswith(
                    "https://"
                )
            ):

                return (
                    "url_inspect",
                    value
                )

        return "url_inspect", None


    # =========================================================
    # LISTENERS
    # =========================================================

    if (
        text == "listeners"
        or "listening ports" in text
        or "ports listening" in text
    ):

        return "listeners", None


    # =========================================================
    # RESOURCES
    # =========================================================

    if any(word in text for word in [
        "ram",
        "memory usage",
        "cpu usage",
        "cpu load",
        "resource usage",
        "resources"
    ]):

        return "resources", None


    # =========================================================
    # UPTIME
    # =========================================================

    if (
        "uptime" in text
        or "how long has kali been running" in text
        or "how long has the system been running" in text
    ):

        return "uptime", None


    # =========================================================
    # PROCESSES
    # =========================================================

    if any(word in text for word in [
        "processes",
        "running processes",
        "top processes",
        "what is running",
        "what's running"
    ]):

        return "processes", None


    # =========================================================
    # SERVICES
    # =========================================================

    if any(word in text for word in [
        "running services",
        "system services",
        "services running"
    ]):

        return "services", None


    # =========================================================
    # DISK
    # =========================================================

    if any(word in text for word in [
        "disk",
        "storage",
        "free space",
        "disk space",
        "hard drive"
    ]):

        return "disk", None


    # =========================================================
    # NETWORK
    # =========================================================

    if any(word in text for word in [
        "my ip",
        "ip address",
        "local ip",
        "network information",
        "network info"
    ]):

        return "network", None


    # =========================================================
    # SYSTEM
    # =========================================================

    if any(word in text for word in [
        "system information",
        "system info",
        "computer information",
        "computer specs",
        "my computer",
        "operating system",
        "os information",
        "what cpu",
        "which cpu",
        "cpu model",
        "processor model"
    ]):

        return "system", None


    # =========================================================
    # HASH
    # =========================================================

    if any(word in text for word in [
        "hash",
        "sha256",
        "sha-256",
        "calculate hash",
        "calculate the hash",
        "hash this",
        "hash file"
    ]):

        parts = command.split()

        if len(parts) >= 2:

            return (
                "hash",
                parts[-1]
            )

        return "hash", None


    # =========================================================
    # PYTHON FILES
    # =========================================================

    if (
        "python files" in text
        or "python file" in text
        or "find py files" in text
    ):

        return "list_files", (
            os.path.expanduser(
                "~/jinx"
            ),
            ".py"
        )


    # =========================================================
    # FILES
    # =========================================================

    if (
        text == "files"
        or text.startswith("files ")
        or "list files" in text
        or "find files" in text
    ):

        parts = command.split(
            maxsplit=1
        )

        if len(parts) == 2:

            return (
                "list_files",
                parts[1]
            )

        return (
            "list_files",
            os.path.expanduser(
                "~/jinx"
            )
        )


    # =========================================================
    # READ FILE
    # =========================================================

    if (
        text.startswith("read ")
        or "show me what's inside" in text
        or "show me what is inside" in text
    ):

        parts = command.split()

        if len(parts) >= 2:

            return (
                "read_file",
                parts[-1]
            )

        return "read_file", None


    # =========================================================
    # SEARCH FILES
    # =========================================================

    if text.startswith("search "):

        try:

            parts = shlex.split(
                command
            )

            if len(parts) >= 3:

                path = parts[1]

                query = " ".join(
                    parts[2:]
                )

                return (
                    "search_files",
                    (path, query)
                )

        except ValueError:

            return None, None


    return None, None


def explain_result(
    user_prompt,
    result
):

    prompt = f"""
The user asked:

{user_prompt}

JINX tool result:

{json.dumps(result, indent=2)}

Explain the result briefly.

Only use the provided result.
Do not invent facts.
Preserve exact numbers and paths.
"""

    return ask_model(
        prompt
    )


def build_conversation_summary():

    messages = get_recent_messages(
        limit=10
    )

    if not messages:

        return "No previous conversation."


    lines = []

    for message in messages:

        role = message.get(
            "role",
            "unknown"
        )

        content = message.get(
            "content",
            ""
        )

        lines.append(
            f"{role}: {content}"
        )

    return "\n".join(lines)


def answer_with_context(
    command
):

    history = build_conversation_summary()

    state = get_all_state()

    state_text = json.dumps(
        state,
        indent=2,
        ensure_ascii=False
    )

    prompt = f"""
User's current message:

{command}

Recent conversation:

{history}

Current JINX agent state:

{state_text}

Answer the user's current message.

Use previous conversation when it is relevant.
Use agent state when it is relevant.
Do not invent information.
Keep the answer concise.
"""

    return ask_model(
        prompt
    )


def run_plan(
    user_request,
    plan
):

    print(
        "\n[JINX PLAN]\n"
    )

    print(
        plan_description(plan)
    )

    print(
        "\n[JINX EXECUTING PLAN]\n"
    )


    set_state(
        "active_task",
        user_request
    )

    set_state(
        "plan_steps",
        len(plan)
    )

    set_state(
        "completed_steps",
        0
    )


    results = []


    for number, step in enumerate(
        plan,
        start=1
    ):

        print(
            f"[{number}/{len(plan)}] "
            f"{step.description}"
        )


        result = run_tool(
            step.tool,
            step.argument
        )


        results.append({
            "step": number,
            "tool": step.tool,
            "description": step.description,
            "result": result
        })


        set_state(
            "completed_steps",
            number
        )

        set_state(
            "last_tool",
            step.tool
        )

        set_state(
            f"step_{number}",
            result
        )


        print(
            json.dumps(
                result,
                indent=2,
                ensure_ascii=False
            )
        )

        print()


    set_state(
        "last_task_results",
        results
    )


    print(
        "[JINX ANALYZING PLAN RESULTS]\n"
    )


    final_prompt = f"""
You are JINX.

The user requested:

{user_request}

JINX executed this plan:

{plan_description(plan)}

The collected results are:

{json.dumps(
    results,
    indent=2,
    ensure_ascii=False
)}

Recent conversation:

{build_conversation_summary()}

Create a concise final report.

Rules:
- Use only the collected results.
- Do not invent findings.
- Distinguish observations from conclusions.
- Preserve exact numbers.
- Preserve IP addresses and ports.
- Mention tool errors.
"""

    final_report = ask_model(
        final_prompt
    )


    print(
        f"JINX:\n{final_report}\n"
    )


    set_state(
        "last_report",
        final_report
    )


def main():

    os.system("clear")

    print(BANNER)

    print(
        "Type 'help' for available commands.\n"
    )


    while True:

        try:

            command = input(
                "jinx> "
            ).strip()


            if not command:

                continue


            lowered = command.lower()


            # =================================================
            # EXIT
            # =================================================

            if lowered == "exit":

                print(
                    "\n[+] JINX shutting down..."
                )

                break


            # =================================================
            # HELP
            # =================================================

            if lowered == "help":

                show_help()

                continue


            # =================================================
            # CLEAR TERMINAL
            # =================================================

            if lowered == "clear":

                os.system("clear")

                print(BANNER)

                continue


            # =================================================
            # HISTORY
            # =================================================

            if lowered == "history":

                messages = get_recent_messages(
                    limit=20
                )

                print(
                    "\n[JINX CONVERSATION]\n"
                )

                if not messages:

                    print(
                        "No conversation history."
                    )

                else:

                    for message in messages:

                        role = message.get(
                            "role",
                            "unknown"
                        )

                        content = message.get(
                            "content",
                            ""
                        )

                        print(
                            f"{role}: {content}"
                        )

                print()

                continue


            # =================================================
            # AGENT STATE
            # =================================================

            if lowered == "state":

                state = get_all_state()

                print(
                    "\n[JINX AGENT STATE]\n"
                )

                print(
                    json.dumps(
                        state,
                        indent=2,
                        ensure_ascii=False
                    )
                )

                print()

                continue


            # =================================================
            # CLEAR CONTEXT
            # =================================================

            if lowered == "clear context":

                clear_context()

                print(
                    "\n[+] Conversation "
                    "and agent state cleared.\n"
                )

                continue


            # =================================================
            # CLEAR STATE
            # =================================================

            if lowered == "clear state":

                clear_state()

                print(
                    "\n[+] Agent state cleared.\n"
                )

                continue


            # =================================================
            # MEMORY
            # =================================================

            if lowered == "memory":

                memories = get_memories()

                print(
                    "\n[JINX MEMORY]\n"
                )

                if not memories:

                    print(
                        "No memories saved."
                    )

                else:

                    for number, memory in enumerate(
                        memories,
                        start=1
                    ):

                        print(
                            f"{number}. {memory}"
                        )

                print()

                continue


            # =================================================
            # REMEMBER
            # =================================================

            if lowered.startswith(
                "remember "
            ):

                memory = command[
                    len("remember "):
                ].strip()


                if not memory:

                    print(
                        "\n[!] Nothing to remember.\n"
                    )

                    continue


                if add_memory(memory):

                    print(
                        "\n[+] Memory saved.\n"
                    )

                else:

                    print(
                        "\n[+] Memory already exists.\n"
                    )

                continue


            # =================================================
            # FORGET ALL MEMORY
            # =================================================

            if lowered == "forget all":

                clear_memories()

                print(
                    "\n[+] All memories deleted.\n"
                )

                continue


            # =================================================
            # STORE USER MESSAGE
            # =================================================

            add_message(
                "user",
                command
            )


            # =================================================
            # PLANNER
            # =================================================

            plan = create_plan(
                command
            )


            if plan:

                run_plan(
                    command,
                    plan
                )

                add_message(
                    "assistant",
                    get_state(
                        "last_report",
                        ""
                    )
                )

                continue


            # =================================================
            # NORMAL TOOL
            # =================================================

            tool_name, argument = detect_tool(
                command
            )


            if tool_name:

                print(
                    f"\n[+] JINX selected tool: "
                    f"{tool_name}"
                )


                if (
                    tool_name == "hash"
                    and argument is None
                ):

                    print(
                        "\n[!] Please provide "
                        "a file path.\n"
                    )

                    continue


                if (
                    tool_name == "read_file"
                    and argument is None
                ):

                    print(
                        "\n[!] Please provide "
                        "a file path.\n"
                    )

                    continue


                if (
                    tool_name == "dns"
                    and not argument
                ):

                    print(
                        "\n[!] Please provide "
                        "a hostname.\n"
                    )

                    continue


                if (
                    tool_name == "port_scan"
                    and not argument
                ):

                    print(
                        "\n[!] Please provide "
                        "a private/lab IP.\n"
                    )

                    continue


                if (
                    tool_name == "url_inspect"
                    and not argument
                ):

                    print(
                        "\n[!] Please provide "
                        "a URL.\n"
                    )

                    continue


                result = run_tool(
                    tool_name,
                    argument
                )


                set_state(
                    "last_tool",
                    tool_name
                )

                set_state(
                    "last_tool_result",
                    result
                )


                print(
                    "\n[JINX TOOL RESULT]\n"
                )


                print(
                    json.dumps(
                        result,
                        indent=2,
                        ensure_ascii=False
                    )
                )


                print(
                    "\n[JINX is analyzing "
                    "the result...]\n"
                )


                explanation = explain_result(
                    command,
                    result
                )


                print(
                    f"JINX: {explanation}\n"
                )


                add_message(
                    "assistant",
                    explanation
                )


                continue


            # =================================================
            # NORMAL CONVERSATION
            # =================================================

            print(
                "\n[JINX is thinking...]\n"
            )


            response = answer_with_context(
                command
            )


            print(
                f"JINX: {response}\n"
            )


            add_message(
                "assistant",
                response
            )


        except KeyboardInterrupt:

            print(
                "\n\n[+] JINX shutting down..."
            )

            break


        except EOFError:

            print(
                "\n[+] JINX shutting down..."
            )

            break


if __name__ == "__main__":

    main()
