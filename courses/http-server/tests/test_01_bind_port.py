"""Stage 1 — Bind to a port: the server must accept a TCP connection on port 4221."""
from harness import server, connect
from http_helpers import PORT


def test_accepts_tcp_connection():
    with server(port=PORT):
        connect(PORT).close()
