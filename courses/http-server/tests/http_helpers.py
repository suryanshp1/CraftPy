"""HTTP client helpers used by the HTTP server stage tests."""

from __future__ import annotations

import gzip
import socket
from dataclasses import dataclass, field

from harness import fail, recv_exact

PORT = 4221


@dataclass
class Response:
    raw_head: bytes
    status_line: str
    status: int
    reason: str
    headers: dict = field(default_factory=dict)  # lower-cased header names
    body: bytes = b""

    def header(self, name: str):
        return self.headers.get(name.lower())


def build_request(method: str, path: str, headers: dict | None = None, body: bytes = b"") -> bytes:
    lines = [f"{method} {path} HTTP/1.1", "Host: localhost:4221"]
    for k, v in (headers or {}).items():
        lines.append(f"{k}: {v}")
    if body and not any(k.lower() == "content-length" for k in (headers or {})):
        lines.append(f"Content-Length: {len(body)}")
    return ("\r\n".join(lines) + "\r\n\r\n").encode() + body


def read_response(sock: socket.socket, logs=None, timeout: float = 5) -> Response:
    """Read exactly one HTTP response (head + Content-Length body) from ``sock``."""
    sock.settimeout(timeout)
    buf = b""
    while b"\r\n\r\n" not in buf:
        try:
            chunk = sock.recv(4096)
        except socket.timeout:
            fail(
                "Timed out waiting for a complete response head (status line + headers + a blank line).\n"
                f"Received so far: {buf!r}\nDid you end the headers with \\r\\n\\r\\n?",
                logs() if callable(logs) else logs,
            )
        if not chunk:
            if not buf:
                fail("The server closed the connection without sending a response.", logs() if callable(logs) else logs)
            fail(
                f"The connection closed before the headers ended with \\r\\n\\r\\n. Received: {buf!r}",
                logs() if callable(logs) else logs,
            )
        buf += chunk
    head, rest = buf.split(b"\r\n\r\n", 1)
    lines = head.decode(errors="replace").split("\r\n")
    status_line = lines[0]
    parts = status_line.split(" ", 2)
    if len(parts) < 2 or not parts[0].startswith("HTTP/1.1") or not parts[1].isdigit():
        fail(f"Invalid status line: {status_line!r}. Expected something like 'HTTP/1.1 200 OK'.",
             logs() if callable(logs) else logs)
    headers = {}
    for line in lines[1:]:
        if ":" not in line:
            fail(f"Invalid header line: {line!r}. Headers look like 'Name: value'.", logs() if callable(logs) else logs)
        k, v = line.split(":", 1)
        headers[k.strip().lower()] = v.strip()
    body = rest
    length = headers.get("content-length")
    if length is not None:
        if not length.isdigit():
            fail(f"Content-Length must be a number, got {length!r}", logs() if callable(logs) else logs)
        n = int(length)
        if len(body) < n:
            body += recv_exact(sock, n - len(body), timeout=timeout, logs=logs)
        elif len(body) > n:
            fail(
                f"Received more body bytes ({len(body)}) than Content-Length says ({n}).",
                logs() if callable(logs) else logs,
            )
    return Response(head, status_line, int(parts[1]), parts[2] if len(parts) > 2 else "", headers, body)


def request(method: str, path: str, headers: dict | None = None, body: bytes = b"", logs=None) -> Response:
    with socket.create_connection(("127.0.0.1", PORT), timeout=5) as s:
        s.sendall(build_request(method, path, headers, body))
        return read_response(s, logs=logs)


def expect_status(resp: Response, status: int, reason: str, logs=None) -> None:
    expected = f"HTTP/1.1 {status} {reason}"
    if resp.status_line != expected:
        fail(f"Expected status line {expected!r}, got {resp.status_line!r}", logs() if callable(logs) else logs)


def expect_header(resp: Response, name: str, value: str, logs=None) -> None:
    got = resp.header(name)
    if got is None:
        fail(f"Missing header {name!r}. Headers received: {resp.headers}", logs() if callable(logs) else logs)
    if got != value:
        fail(f"Header {name!r}: expected {value!r}, got {got!r}", logs() if callable(logs) else logs)


def gunzip(data: bytes, logs=None) -> bytes:
    try:
        return gzip.decompress(data)
    except Exception as exc:  # noqa: BLE001
        fail(f"The body is not valid gzip data ({exc}). First bytes: {data[:20]!r}", logs() if callable(logs) else logs)
        raise
