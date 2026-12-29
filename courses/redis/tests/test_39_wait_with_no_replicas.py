"""Stage 39 — WAIT returns 0 immediately when no replicas are connected."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_wait_no_replicas():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("WAIT", "0", "500", logs=prog.logs), 0, "WAIT 0 500", prog.logs())
            expect_eq(c.cmd("WAIT", "2", "150", logs=prog.logs), 0, "WAIT 2 150", prog.logs())
