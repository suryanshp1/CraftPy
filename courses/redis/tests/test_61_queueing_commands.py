"""Stage 61 — Commands inside MULTI return +QUEUED and are not yet applied."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_queueing_commands():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c1, RedisClient(port) as c2:
            c1.cmd("MULTI", logs=prog.logs)
            expect_eq(c1.cmd("SET", "foo", "41", logs=prog.logs), "QUEUED", "QUEUED SET", prog.logs())
            expect_eq(c1.cmd("INCR", "foo", logs=prog.logs), "QUEUED", "QUEUED INCR", prog.logs())
            expect_eq(c2.cmd("GET", "foo", logs=prog.logs), None, "not yet applied", prog.logs())
