"""Stage 45 — XADD supports partially auto-generated IDs (<ms>-*)."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_partial_auto_ids():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("XADD", "s", "0-*", "a", "1", logs=prog.logs), "0-1", "0-* first", prog.logs())
            expect_eq(c.cmd("XADD", "s", "1-*", "a", "2", logs=prog.logs), "1-0", "1-* first", prog.logs())
            expect_eq(c.cmd("XADD", "s", "1-*", "a", "3", logs=prog.logs), "1-1", "1-* second", prog.logs())
            expect_eq(c.cmd("XADD", "s", "5-*", "a", "4", logs=prog.logs), "5-0", "5-* jump", prog.logs())
