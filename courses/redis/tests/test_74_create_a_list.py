"""Stage 74 — RPUSH creates a list and returns length 1."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_create_list():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("RPUSH", "mylist", "a", logs=prog.logs), 1, "RPUSH new list", prog.logs())
            expect_eq(c.cmd("TYPE", "mylist", logs=prog.logs), "list", "TYPE list", prog.logs())
