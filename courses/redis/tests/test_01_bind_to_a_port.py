"""Stage 1 — Bind to a port: accept a TCP connection on 127.0.0.1:6379."""
from harness import connect, server
from redis_helpers import DEFAULT_PORT


def test_accepts_tcp_connection():
    with server(port=DEFAULT_PORT):
        sock = connect(DEFAULT_PORT)
        sock.close()
