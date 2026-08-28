from tools.system import (
    get_system_info,
    get_resource_usage,
    get_uptime,
    get_processes,
    get_services
)

from tools.files import (
    get_disk_usage,
    hash_file,
    list_files,
    read_file,
    search_files
)

from tools.network import (
    get_network_info
)

from tools.web import (
    search_web,
    fetch_page
)

from tools.security import (
    resolve_host,
    scan_ports,
    inspect_url,
    get_listening_ports
)


TOOLS = {
    # System
    "system": get_system_info,
    "resources": get_resource_usage,
    "uptime": get_uptime,
    "processes": get_processes,
    "services": get_services,

    # Files
    "disk": get_disk_usage,
    "network": get_network_info,
    "hash": hash_file,
    "list_files": list_files,
    "read_file": read_file,
    "search_files": search_files,

    # Web
    "web_search": search_web,
    "web_fetch": fetch_page,

    # Security
    "dns": resolve_host,
    "port_scan": scan_ports,
    "url_inspect": inspect_url,
    "listeners": get_listening_ports,
}


def run_tool(tool_name, argument=None):

    if tool_name not in TOOLS:

        return {
            "error": f"Unknown tool: {tool_name}"
        }

    tool = TOOLS[tool_name]

    try:

        if isinstance(argument, tuple):

            return tool(*argument)

        if argument is not None:

            return tool(argument)

        return tool()

    except Exception as e:

        return {
            "error": str(e)
        }
