"""Stage 13 — Concurrent persistent connections."""
import socket

from harness import server, expect_eq
from http_helpers import PORT, build_request, read_response


def test_interleaved_connections():
    with server(port=PORT) as prog:
        socks = [socket.create_connection(("127.0.0.1", PORT), timeout=5) for _ in range(3)]
        try:
            for round_no in range(2):
                for i, s in enumerate(socks):
                    word = f"c{i}r{round_no}"
                    s.sendall(build_request("GET", f"/echo/{word}"))
                    expect_eq(read_response(s, logs=prog.logs).body, word.encode(), "echo body", logs=prog.logs())
        finally:
            for s in socks:
                s.close()
