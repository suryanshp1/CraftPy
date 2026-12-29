"""Stage 1 — Bind to a port: the broker must accept a TCP connection on port 9092."""
from harness import server, connect
from kafka_helpers import PORT


def test_accepts_tcp_connection():
    with server(port=PORT):
        connect(PORT).close()
