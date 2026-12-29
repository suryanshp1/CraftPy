"""Stage 69 — WATCH monitors multiple keys and aborts if any key changes."""
from harness import expect_eq, server
from redis_helpers import NULL_ARRAY, RedisClient, free_port


def test_watch_multiple_keys():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c1, RedisClient(port) as c2:
            c1.cmd("SET", "a", "1", logs=prog.logs)
            c1.cmd("SET", "b", "2", logs=prog.logs)
            c1.cmd("WATCH", "a", "b", logs=prog.logs)
            c2.cmd("INCR", "b", logs=prog.logs)
            c1.cmd("MULTI", logs=prog.logs)
            c1.cmd("SET", "a", "9", logs=prog.logs)
            expect_eq(c1.cmd("EXEC", logs=prog.logs), NULL_ARRAY, "aborted when b changed", prog.logs())
            expect_eq(c2.cmd("GET", "a", logs=prog.logs), "1", "a unchanged", prog.logs())
