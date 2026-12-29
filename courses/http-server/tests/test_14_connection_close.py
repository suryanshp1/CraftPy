"""Stage 14 — Connection closure: honour 'Connection: close'."""
import socket

from harness import server, expect_eq, fail
from http_helpers import PORT, build_request, read_response, expect_header


def test_close_header_closes_connection():
    with server(port=PORT) as prog:
        with socket.create_connection(("127.0.0.1", PORT), timeout=5) as s:
            s.sendall(build_request("GET", "/echo/one"))
            expect_eq(read_response(s, logs=prog.logs).body, b"one", "first body", logs=prog.logs())
            s.sendall(build_request("GET", "/echo/two", headers={"Connection": "close"}))
            r = read_response(s, logs=prog.logs)
            expect_eq(r.body, b"two", "second body", logs=prog.logs())
            expect_header(r, "Connection", "close", logs=prog.logs)
            s.settimeout(3)
            try:
                extra = s.recv(1)
            except socket.timeout:
                fail("After 'Connection: close' the server must close the TCP connection, but it stayed open.",
                     prog.logs())
            except ConnectionResetError:
                extra = b""
            expect_eq(extra, b"", "data after close (expected the connection to be closed)", logs=prog.logs())
