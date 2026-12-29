"""Stage 42 — TYPE command reports string, list, stream, zset, or none."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_type_command():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("TYPE", "missing", logs=prog.logs), "none", "TYPE missing", prog.logs())
            c.cmd("SET", "s", "val", logs=prog.logs)
            expect_eq(c.cmd("TYPE", "s", logs=prog.logs), "string", "TYPE string", prog.logs())
