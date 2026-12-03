"""Edge cache server (Person 2).

Usage:
    python edge.py East 8001
    python edge.py West 8002

Each process keeps its own in-memory cache (a dict) for its whole lifetime.
On a cache hit it answers immediately; on a miss it acts as a client of the
load balancer (port 9000), stores the result, and replies to the viewer.

Protocol: one UTF-8 line per message, terminated by "\n".
    Viewer -> edge:      GET <filename>
    Edge   -> balancer:  GET <filename>
    Balancer -> edge:    OK <text>  |  ERR <reason>
    Edge   -> viewer:    HIT <text> |  MISS <text>  |  ERR <reason>
"""

import socket
import sys

HOST = "127.0.0.1"
BALANCER_PORT = 9000


def send_line(sock, line):
    """Send one newline-terminated UTF-8 line."""
    sock.sendall((line + "\n").encode("utf-8"))


def read_line(sock):
    """Read one full line (through the newline) and return it without the newline.

    Returns an empty string if the peer closed the connection without sending anything.
    """
    with sock.makefile("rb") as f:
        data = f.readline()
    return data.decode("utf-8").rstrip("\r\n")


def fetch_from_balancer(filename):
    """Ask the load balancer for a file.

    Returns a (status, text) tuple where status is "OK" or "ERR".
    """
    try:
        with socket.create_connection((HOST, BALANCER_PORT), timeout=5) as sock:
            send_line(sock, "GET " + filename)
            reply = read_line(sock)
    except OSError:
        return "ERR", "balancer unavailable"

    if not reply:
        return "ERR", "empty reply from balancer"

    status, _, text = reply.partition(" ")
    if status == "OK":
        return "OK", text
    if status == "ERR":
        return "ERR", text or "unknown error"
    return "ERR", "malformed reply from balancer"


def handle_request(conn, edge_name, cache):
    """Serve one viewer request using (and updating) this edge's cache."""
    request = read_line(conn)
    parts = request.split(" ")

    if len(parts) != 2 or parts[0] != "GET" or not parts[1]:
        send_line(conn, "ERR bad request")
        print(f"[{edge_name}] bad request {request!r} -> ERR", flush=True)
        return

    filename = parts[1]

    if filename in cache:
        send_line(conn, "HIT " + cache[filename])
        print(f"[{edge_name}] {filename} -> HIT", flush=True)
        return

    status, text = fetch_from_balancer(filename)
    if status == "OK":
        cache[filename] = text
        send_line(conn, "MISS " + text)
        print(f"[{edge_name}] {filename} -> MISS (fetched from balancer, cached)", flush=True)
    else:
        send_line(conn, "ERR " + text)
        print(f"[{edge_name}] {filename} -> ERR {text} (cache unchanged)", flush=True)


def main():
    if len(sys.argv) != 3:
        print("Usage: python edge.py <EdgeName> <port>")
        sys.exit(1)

    edge_name = sys.argv[1]
    try:
        port = int(sys.argv[2])
    except ValueError:
        print("Port must be a number")
        sys.exit(1)

    cache = {}  # lives for the whole process, shared across all requests

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, port))
        server.listen()
        print(f"[{edge_name}] edge listening on {HOST}:{port}", flush=True)

        while True:
            conn, _addr = server.accept()
            with conn:
                try:
                    handle_request(conn, edge_name, cache)
                except OSError as e:
                    print(f"[{edge_name}] connection error: {e}", flush=True)


if __name__ == "__main__":
    main()
