import os
import platform
import socket
import shutil
import subprocess


def get_system_info():
    return {
        "os": f"{platform.system()} {platform.release()}",
        "kernel": platform.version(),
        "machine": platform.machine(),
        "hostname": socket.gethostname(),
        "python": platform.python_version(),
        "architecture": platform.architecture()[0],
        "cpu_model": get_cpu_model(),
        "cpu_count": os.cpu_count(),
    }


def get_cpu_model():
    try:
        with open(
            "/proc/cpuinfo",
            "r",
            encoding="utf-8"
        ) as file:

            for line in file:

                if line.startswith("model name"):

                    return line.split(
                        ":",
                        1
                    )[1].strip()

    except Exception:

        return platform.processor() or "Unknown"


def get_resource_usage():
    result = {}

    # CPU load
    try:

        load1, load5, load15 = os.getloadavg()

        result["cpu_load"] = {
            "1_minute": round(load1, 2),
            "5_minutes": round(load5, 2),
            "15_minutes": round(load15, 2),
        }

    except (AttributeError, OSError):

        result["cpu_load"] = {
            "error": "CPU load unavailable"
        }

    # RAM
    try:

        meminfo = {}

        with open(
            "/proc/meminfo",
            "r",
            encoding="utf-8"
        ) as file:

            for line in file:

                key, value = line.split(
                    ":",
                    1
                )

                parts = value.strip().split()

                if parts and parts[0].isdigit():

                    meminfo[key] = int(
                        parts[0]
                    ) * 1024

        total = meminfo.get(
            "MemTotal",
            0
        )

        available = meminfo.get(
            "MemAvailable",
            0
        )

        used = max(
            total - available,
            0
        )

        result["ram"] = {
            "total_gb": round(
                total / (1024 ** 3),
                2
            ),
            "used_gb": round(
                used / (1024 ** 3),
                2
            ),
            "available_gb": round(
                available / (1024 ** 3),
                2
            ),
            "used_percent": round(
                (used / total) * 100,
                2
            ) if total else None,
        }

    except Exception as e:

        result["ram"] = {
            "error": str(e)
        }

    # Root disk
    try:

        total, used, free = shutil.disk_usage("/")

        result["disk"] = {
            "total_gb": round(
                total / (1024 ** 3),
                2
            ),
            "used_gb": round(
                used / (1024 ** 3),
                2
            ),
            "free_gb": round(
                free / (1024 ** 3),
                2
            ),
            "used_percent": round(
                (used / total) * 100,
                2
            ),
        }

    except Exception as e:

        result["disk"] = {
            "error": str(e)
        }

    return result


def get_uptime():

    try:

        with open(
            "/proc/uptime",
            "r",
            encoding="utf-8"
        ) as file:

            seconds = float(
                file.read().split()[0]
            )

        days = int(
            seconds // 86400
        )

        hours = int(
            (seconds % 86400) // 3600
        )

        minutes = int(
            (seconds % 3600) // 60
        )

        remaining_seconds = int(
            seconds % 60
        )

        return {
            "seconds": int(seconds),
            "formatted": (
                f"{days}d "
                f"{hours}h "
                f"{minutes}m "
                f"{remaining_seconds}s"
            )
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def get_processes(limit=15):

    try:

        command = [
            "ps",
            "-eo",
            "pid,comm,%cpu,%mem",
            "--sort=-%cpu"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=True
        )

        lines = result.stdout.strip().splitlines()

        processes = []

        for line in lines[1:limit + 1]:

            parts = line.split(
                None,
                3
            )

            if len(parts) != 4:
                continue

            pid, name, cpu, memory = parts

            processes.append({
                "pid": pid,
                "name": name,
                "cpu_percent": cpu,
                "memory_percent": memory,
            })

        return {
            "count": len(processes),
            "processes": processes
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def get_services():

    try:

        result = subprocess.run(
            [
                "systemctl",
                "list-units",
                "--type=service",
                "--state=running",
                "--no-pager",
                "--no-legend"
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False
        )

        services = []

        for line in result.stdout.strip().splitlines():

            parts = line.split(
                None,
                4
            )

            if not parts:
                continue

            service_name = parts[0]

            description = (
                parts[4]
                if len(parts) >= 5
                else ""
            )

            services.append({
                "service": service_name,
                "description": description
            })

        return {
            "count": len(services),
            "services": services
        }

    except Exception as e:

        return {
            "error": str(e)
        }
