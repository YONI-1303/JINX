from dataclasses import dataclass
from typing import Optional


@dataclass
class PlanStep:

    tool: str

    argument: Optional[object] = None

    description: str = ""


def create_plan(command):

    text = command.lower().strip()

    # =========================================================
    # FULL MACHINE INVESTIGATION
    # =========================================================

    if any(phrase in text for phrase in [
        "investigate my machine",
        "investigate my computer",
        "analyze my machine",
        "analyze my computer",
        "audit my machine",
        "audit my computer",
        "check my machine",
        "check my computer",
        "system audit",
        "system investigation",
        "full system check",
        "full machine check",
        "security check on my machine",
        "check my system"
    ]):

        return [

            PlanStep(
                "system",
                description=(
                    "Collect system information"
                )
            ),

            PlanStep(
                "resources",
                description=(
                    "Check CPU, RAM and disk usage"
                )
            ),

            PlanStep(
                "uptime",
                description=(
                    "Check system uptime"
                )
            ),

            PlanStep(
                "processes",
                description=(
                    "Inspect running processes"
                )
            ),

            PlanStep(
                "services",
                description=(
                    "Inspect running services"
                )
            ),

            PlanStep(
                "listeners",
                description=(
                    "Inspect TCP listening ports"
                )
            )
        ]


    # =========================================================
    # SYSTEM HEALTH
    # =========================================================

    if any(phrase in text for phrase in [
        "system health",
        "health check",
        "computer health",
        "machine health",
        "check system health"
    ]):

        return [

            PlanStep(
                "system",
                description=(
                    "Collect system information"
                )
            ),

            PlanStep(
                "resources",
                description=(
                    "Check CPU, RAM and disk usage"
                )
            ),

            PlanStep(
                "uptime",
                description=(
                    "Check system uptime"
                )
            )
        ]


    # =========================================================
    # SECURITY AUDIT
    # =========================================================

    if any(phrase in text for phrase in [
        "security audit",
        "security check",
        "local security check",
        "basic security audit",
        "audit my system"
    ]):

        return [

            PlanStep(
                "system",
                description=(
                    "Identify the operating environment"
                )
            ),

            PlanStep(
                "resources",
                description=(
                    "Check system resource usage"
                )
            ),

            PlanStep(
                "processes",
                description=(
                    "Inspect running processes"
                )
            ),

            PlanStep(
                "services",
                description=(
                    "Inspect running services"
                )
            ),

            PlanStep(
                "listeners",
                description=(
                    "Inspect TCP listening ports"
                )
            )
        ]


    # =========================================================
    # LAB TARGET INVESTIGATION
    # =========================================================

    if text.startswith(
        "investigate "
    ):

        target = command[
            len("investigate "):
        ].strip()

        if target:

            parts = target.split(".")

            if len(parts) == 4:

                return [

                    PlanStep(
                        "dns",
                        target,
                        "Resolve the target"
                    ),

                    PlanStep(
                        "port_scan",
                        target,
                        "Check common TCP ports"
                    )
                ]


    return []


def plan_description(plan):

    lines = []

    for number, step in enumerate(
        plan,
        start=1
    ):

        lines.append(
            f"{number}. {step.description}"
        )

    return "\n".join(lines)
