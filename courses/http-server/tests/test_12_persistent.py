"""Stage 12 — Persistent connections: several requests on one TCP connection."""
import socket

from harness import server, expect_eq
from http_helpers import PORT, build_request, read_response, expect_status


def test_two_requests_one_connection():
    with server(port=PORT) as prog:
        with socket.create_connection(("127.0.0.1", PORT), timeout=5) as s:
            s.sendall(build_request("GET", "/echo/first"))
            r1 = read_response(s, logs=prog.logs)
            expect_status(r1, 200, "OK", logs=prog.logs)
            expect_eq(r1.body, b"first", "body of first response", logs=prog.logs())
            s.sendall(build_request("GET", "/user-agent", headers={"User-Agent": "keep/alive"}))
            r2 = read_response(s, logs=prog.logs)
            expect_eq(r2.body, b"keep/alive", "body of second response (same connection)", logs=prog.logs())
            s.sendall(build_request("GET", "/nope"))
            expect_status(read_response(s, logs=prog.logs), 404, "Not Found", logs=prog.logs)
