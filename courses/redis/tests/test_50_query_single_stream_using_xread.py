"""Stage 50 — XREAD queries entries strictly newer than ID on a single stream."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_xread_single_stream():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("XADD", "s", "0-1", "temp", "10", logs=prog.logs)
            c.cmd("XADD", "s", "0-2", "temp", "20", logs=prog.logs)
            expect_eq(
                c.cmd("XREAD", "STREAMS", "s", "0-1", logs=prog.logs),
                [["s", [["0-2", ["temp", "20"]]]]],
                "XREAD single stream",
                prog.logs(),
            )
