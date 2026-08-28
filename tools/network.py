import socket


def get_network_info():
    hostname = socket.gethostname()

    try:
        local_ip = socket.gethostbyname(hostname)
    except socket.error:
        local_ip = "Unable to determine"

    return {
        "hostname": hostname,
        "local_ip": local_ip,
    }
