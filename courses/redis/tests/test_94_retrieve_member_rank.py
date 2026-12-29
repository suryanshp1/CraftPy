"""Stage 94 — ZRANK returns 0-based rank ordered by (score, member)."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_zrank():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("ZADD", "z", "10", "bob", "10", "alice", "20", "carol", logs=prog.logs)
            expect_eq(c.cmd("ZRANK", "z", "alice", logs=prog.logs), 0, "tie-break alice", prog.logs())
            expect_eq(c.cmd("ZRANK", "z", "bob", logs=prog.logs), 1, "tie-break bob", prog.logs())
            expect_eq(c.cmd("ZRANK", "z", "carol", logs=prog.logs), 2, "carol", prog.logs())
            expect_eq(c.cmd("ZRANK", "z", "missing", logs=prog.logs), None, "missing member", prog.logs())
