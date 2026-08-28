import ipaddress
import socket
import urllib.error
import urllib.request


DEFAULT_PORTS = [
    21,
    22,
    23,
    25,
    53,
    80,
    110,
    135,
    139,
    143,
    443,
    445,
    3306,
    3389,
    5432,
    5900,
    8080,
    8443,
]

CONNECT_TIMEOUT = 0.6


def _is_allowed_target(host):
    """
    Only allow localhost or private IPv4 targets.
    This keeps the scanner intended for local/lab use.
    """

    try:
        ip = ipaddress.ip_address(host)

        if ip.version != 4:
            return False

        return (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
        )

    except ValueError:
        return False


def resolve_host(host):

    host = host.strip()

    if not host:
        return {
            "error": "Host is empty."
        }

    try:

        results = socket.getaddrinfo(
            host,
            None,
            socket.AF_UNSPEC,
            socket.SOCK_STREAM
        )

        addresses = sorted({
            item[4][0]
            for item in results
        })

        return {
            "host": host,
            "addresses": addresses,
            "count": len(addresses)
        }

    except socket.gaierror as e:

        return {
            "host": host,
            "error": f"DNS resolution failed: {e}"
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def scan_ports(host, ports=None):

    host = host.strip()

    if not _is_allowed_target(host):

        return {
            "error": (
                "Target rejected. "
                "Port scanning is restricted "
                "to localhost/private lab IPs."
            )
        }

    if ports is None:

        ports = DEFAULT_PORTS

    clean_ports = []

    for port in ports:

        try:

            port = int(port)

            if 1 <= port <= 65535:

                clean_ports.append(port)

        except (TypeError, ValueError):

            continue

    clean_ports = sorted(
        set(clean_ports)
    )

    if len(clean_ports) > 50:

        return {
            "error": (
                "Too many ports requested. "
                "Maximum is 50."
            )
        }

    open_ports = []

    for port in clean_ports:

        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        sock.settimeout(
            CONNECT_TIMEOUT
        )

        try:

            result = sock.connect_ex(
                (host, port)
            )

            if result == 0:

                try:

                    service = socket.getservbyport(
                        port,
                        "tcp"
                    )

                except OSError:

                    service = "unknown"

                open_ports.append({
                    "port": port,
                    "protocol": "tcp",
                    "service": service
                })

        except OSError:

            pass

        finally:

            sock.close()

    return {
        "target": host,
        "ports_checked": len(clean_ports),
        "open_ports": open_ports,
        "open_count": len(open_ports)
    }


def inspect_url(url):

    url = url.strip()

    if not (
        url.startswith("http://")
        or url.startswith("https://")
    ):

        return {
            "error": (
                "URL must begin with "
                "http:// or https://"
            )
        }

    request = urllib.request.Request(
        url,
        method="GET",
        headers={
            "User-Agent": (
                "JINX-Security-Inspector/1.0"
            )
        }
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=10
        ) as response:

            headers = {
                key: value
                for key, value in response.headers.items()
            }

            return {
                "url": response.geturl(),
                "status": response.status,
                "headers": headers
            }

    except urllib.error.HTTPError as e:

        return {
            "url": url,
            "status": e.code,
            "headers": dict(e.headers),
            "error": str(e)
        }

    except urllib.error.URLError as e:

        return {
            "url": url,
            "error": f"Connection error: {e.reason}"
        }

    except Exception as e:

        return {
            "url": url,
            "error": str(e)
        }


def get_listening_ports():

    results = []

    try:

        with open(
            "/proc/net/tcp",
            "r",
            encoding="utf-8"
        ) as file:

            lines = file.readlines()[1:]

        for line in lines:

            parts = line.split()

            if len(parts) < 4:
                continue

            local_address = parts[1]
            state = parts[3]

            # 0A = TCP LISTEN
            if state != "0A":
                continue

            ip_hex, port_hex = local_address.split(
                ":"
            )

            port = int(
                port_hex,
                16
            )

            ip_bytes = bytes.fromhex(
                ip_hex
            )

            ip = socket.inet_ntoa(
                ip_bytes[::-1]
            )

            try:

                service = socket.getservbyport(
                    port,
                    "tcp"
                )

            except OSError:

                service = "unknown"

            results.append({
                "address": ip,
                "port": port,
                "protocol": "tcp",
                "service": service
            })

        return {
            "count": len(results),
            "listeners": results
        }

    except FileNotFoundError:

        return {
            "error": "/proc/net/tcp is unavailable."
        }

    except Exception as e:

        return {
            "error": str(e)
        }
