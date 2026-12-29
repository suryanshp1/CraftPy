"""Reference solution for Build your own HTTP server (all stages)."""

import argparse
import gzip
import os
import socket
import threading

REASONS = {200: "OK", 201: "Created", 404: "Not Found", 400: "Bad Request", 405: "Method Not Allowed"}


def read_request(conn: socket.socket, buf: bytes):
    """Return (method, path, headers, body, leftover) or None when the client closed."""
    while b"\r\n\r\n" not in buf:
        chunk = conn.recv(4096)
        if not chunk:
            return None
        buf += chunk
    head, rest = buf.split(b"\r\n\r\n", 1)
    lines = head.decode("latin-1").split("\r\n")
    method, path, _version = lines[0].split(" ", 2)
    headers = {}
    for line in lines[1:]:
        name, _, value = line.partition(":")
        headers[name.strip().lower()] = value.strip()
    length = int(headers.get("content-length", "0"))
    while len(rest) < length:
        chunk = conn.recv(4096)
        if not chunk:
            break
        rest += chunk
    return method, path, headers, rest[:length], rest[length:]


def build_response(status: int, body: bytes = b"", headers: dict | None = None) -> bytes:
    lines = [f"HTTP/1.1 {status} {REASONS[status]}"]
    headers = dict(headers or {})
    if body or "Content-Type" in headers:
        headers["Content-Length"] = str(len(body))
    for k, v in headers.items():
        lines.append(f"{k}: {v}")
    return ("\r\n".join(lines) + "\r\n\r\n").encode() + body


def route(method, path, headers, body, directory):
    if path == "/":
        return 200, b"", {}
    if path.startswith("/echo/"):
        return 200, path[len("/echo/"):].encode(), {"Content-Type": "text/plain"}
    if path == "/user-agent":
        return 200, headers.get("user-agent", "").encode(), {"Content-Type": "text/plain"}
    if path.startswith("/files/") and directory:
        name = path[len("/files/"):]
        full = os.path.realpath(os.path.join(directory, name))
        if not full.startswith(os.path.realpath(directory)):
            return 404, b"", {}
        if method == "GET":
            if os.path.isfile(full):
                with open(full, "rb") as f:
                    return 200, f.read(), {"Content-Type": "application/octet-stream"}
            return 404, b"", {}
        if method == "POST":
            with open(full, "wb") as f:
                f.write(body)
            return 201, b"", {}
    return 404, b"", {}


def handle(conn: socket.socket, directory):
    buf = b""
    with conn:
        while True:
            req = read_request(conn, buf)
            if req is None:
                return
            method, path, headers, body, buf = req
            status, resp_body, resp_headers = route(method, path, headers, body, directory)
            encodings = [e.strip() for e in headers.get("accept-encoding", "").split(",")]
            if "gzip" in encodings:
                resp_headers["Content-Encoding"] = "gzip"
                resp_body = gzip.compress(resp_body)
                resp_headers.setdefault("Content-Type", "text/plain")
            close = headers.get("connection", "").lower() == "close"
            if close:
                resp_headers["Connection"] = "close"
            conn.sendall(build_response(status, resp_body, resp_headers))
            if close:
                return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory")
    args = parser.parse_args()
    server = socket.create_server(("localhost", 4221))
    while True:
        conn, _ = server.accept()
        threading.Thread(target=handle, args=(conn, args.directory), daemon=True).start()


if __name__ == "__main__":
    main()
