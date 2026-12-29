"""Stage 31 — Master responds +OK to REPLCONF commands during handshake."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_master_receive_replconf():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("PING", logs=prog.logs), "PONG", "PING", prog.logs())
            expect_eq(c.cmd("REPLCONF", "listening-port", "6380", logs=prog.logs), "OK", "REPLCONF port", prog.logs())
            expect_eq(c.cmd("REPLCONF", "capa", "psync2", logs=prog.logs), "OK", "REPLCONF capa", prog.logs())
