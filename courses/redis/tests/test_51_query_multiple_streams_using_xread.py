"""Stage 51 — XREAD queries multiple streams in one call."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_xread_multiple_streams():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("XADD", "s1", "0-1", "a", "1", logs=prog.logs)
            c.cmd("XADD", "s2", "0-1", "b", "2", logs=prog.logs)
            expect_eq(
                c.cmd("XREAD", "STREAMS", "s1", "s2", "0-0", "0-0", logs=prog.logs),
                [["s1", [["0-1", ["a", "1"]]]], ["s2", [["0-1", ["b", "2"]]]]],
                "XREAD multiple streams",
                prog.logs(),
            )
