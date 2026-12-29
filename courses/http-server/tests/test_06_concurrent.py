"""Stage 6 — Concurrent connections: several clients connected at the same time."""
import socket

from harness import server
from http_helpers import PORT, build_request, read_response, expect_status


def test_handles_concurrent_clients():
    with server(port=PORT) as prog:
        # Open several connections first, *then* send requests in reverse order.
        # A server that handles one client at a time will hang on the first one.
        socks = [socket.create_connection(("127.0.0.1", PORT), timeout=5) for _ in range(4)]
        try:
            for s in reversed(socks):
                s.sendall(build_request("GET", "/"))
                expect_status(read_response(s, logs=prog.logs, timeout=3), 200, "OK", logs=prog.logs)
        finally:
            for s in socks:
                s.close()
        # And the server is still alive afterwards.
        with socket.create_connection(("127.0.0.1", PORT), timeout=5) as s:
            s.sendall(build_request("GET", "/"))
            expect_status(read_response(s, logs=prog.logs), 200, "OK", logs=prog.logs)
