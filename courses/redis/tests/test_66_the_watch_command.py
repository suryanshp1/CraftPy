"""Stage 66 — WATCH monitors a key and returns +OK."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_watch_command():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SET", "k", "v", logs=prog.logs)
            expect_eq(c.cmd("WATCH", "k", logs=prog.logs), "OK", "WATCH reply", prog.logs())
