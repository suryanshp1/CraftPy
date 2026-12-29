"""Stage 43 — XADD creates a stream and TYPE reports stream."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_create_stream():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("XADD", "events", "1526919030474-0", "temp", "36", logs=prog.logs), "1526919030474-0", "XADD id", prog.logs())
            expect_eq(c.cmd("TYPE", "events", logs=prog.logs), "stream", "TYPE stream", prog.logs())
