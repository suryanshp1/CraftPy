"""Stage 47 — XRANGE queries entries within an inclusive ID range."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_xrange_entries():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("XADD", "s", "0-1", "k", "v1", logs=prog.logs)
            c.cmd("XADD", "s", "0-2", "k", "v2", logs=prog.logs)
            c.cmd("XADD", "s", "0-3", "k", "v3", logs=prog.logs)
            expect_eq(
                c.cmd("XRANGE", "s", "0-2", "0-3", logs=prog.logs),
                [["0-2", ["k", "v2"]], ["0-3", ["k", "v3"]]],
                "XRANGE inclusive",
                prog.logs(),
            )
