"""Stage 48 — XRANGE supports - as the minimum start ID."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_xrange_minus():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("XADD", "s", "0-1", "a", "1", logs=prog.logs)
            c.cmd("XADD", "s", "0-2", "a", "2", logs=prog.logs)
            c.cmd("XADD", "s", "0-3", "a", "3", logs=prog.logs)
            expect_eq(
                c.cmd("XRANGE", "s", "-", "0-2", logs=prog.logs),
                [["0-1", ["a", "1"]], ["0-2", ["a", "2"]]],
                "XRANGE - 0-2",
                prog.logs(),
            )
