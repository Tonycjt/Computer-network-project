"""load_balancer.py - round-robin load balancer for the two origins

Run:  python load_balancer.py

Listens on 127.0.0.1:9000 and sends successive requests to origin ports
9101 (A) and 9102 (B) in turn. The origin's reply is passed back unchanged.
"""
import socket

HOST = "127.0.0.1"
PORT = 9000
CONNECT_TIMEOUT = 3.0


def forward_request(request, origin_port):
    """Send one request line to the origin and return its one-line reply.

    Returns "ERR origin unavailable" if the connection fails.
    """
    try:
        with socket.create_connection((HOST, origin_port), timeout=CONNECT_TIMEOUT) as s:
            s.sendall((request + "\n").encode("utf-8"))
            with s.makefile("rb") as reader:
                reply = reader.readline().decode("utf-8").rstrip("\r\n")
        if not reply:
            return "ERR origin unavailable"
        return reply
    except OSError:  # includes timeouts and refused connections
        return "ERR origin unavailable"


def main():
    origins = [9101, 9102]
    names = ["A", "B"]
    next_index = 0

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"[Balancer] listening on {HOST}:{PORT}", flush=True)

        while True:
            conn, _ = server.accept()
            with conn, conn.makefile("rb") as reader:
                request = reader.readline().decode("utf-8", errors="replace").strip()
                parts = request.split()

                if len(parts) != 2 or parts[0] != "GET":
                    print(f"[Balancer] bad request: {request!r}", flush=True)
                    reply = "ERR bad request"
                else:
                    index = next_index
                    next_index = (next_index + 1) % len(origins)  # round robin
                    print(f"[Balancer] {request} -> Origin {names[index]} "
                          f"(port {origins[index]})", flush=True)
                    reply = forward_request(request, origins[index])

                conn.sendall((reply + "\n").encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
