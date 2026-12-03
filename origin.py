"""origin.py - origin server for the CDN simulation

Run:  python origin.py <name> <port>
        python origin.py A 9101
        python origin.py B 9102

Protocol (one UTF-8 line per message, one request per TCP connection):
    request: GET segment1.txt
    reply:   OK <text>   or   ERR <reason>
"""
import os
import socket
import sys

HOST = "127.0.0.1"
CONTENT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
ALLOWED_FILES = {"segment1.txt"}


def read_segment(filename):
    """Return the text of an allowed file.

    Raises an error for an unknown file name or if the
    file is missing from the content folder.
    """
    if filename not in ALLOWED_FILES:
        raise ValueError("unknown file " + filename)
    path = os.path.join(CONTENT_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read().rstrip("\r\n")


def handle_request(conn, origin_name):
    """Read one GET line, then send OK <text> or ERR <reason>."""
    with conn, conn.makefile("rb") as reader:
        line = reader.readline().decode("utf-8", errors="replace").strip()
        parts = line.split()

        if len(parts) != 2 or parts[0] != "GET":
            reply = "ERR bad request"
            print(f"[Origin {origin_name}] bad request: {line!r}", flush=True)
        else:
            filename = parts[1]
            print(f"[Origin {origin_name}] request for {filename}", flush=True)
            try:
                reply = "OK " + read_segment(filename)
            except ValueError as e:
                reply = "ERR " + str(e)
            except FileNotFoundError:
                reply = "ERR file not found"
            except OSError as e:
                reply = "ERR could not read file: " + str(e)

        conn.sendall((reply + "\n").encode("utf-8"))


def main():
    if len(sys.argv) != 3:
        print("Usage: python origin.py <name> <port>")
        sys.exit(1)
    origin_name = sys.argv[1]
    try:
        port = int(sys.argv[2])
    except ValueError:
        print("Port must be a number")
        sys.exit(1)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, port))
        server.listen()
        print(f"[Origin {origin_name}] listening on {HOST}:{port}", flush=True)
        while True:
            conn, _ = server.accept()
            handle_request(conn, origin_name)  # one request per connection


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
