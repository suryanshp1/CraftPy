"""Stage 84 — BLPOP with timeout returns null array when nothing arrives in time."""
import time
from harness import check, expect_eq, server
from redis_helpers import NULL_ARRAY, RedisClient, free_port


def test_blpop_timeout():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            t0 = time.monotonic()
            res = c.cmd("BLPOP", "empty_q", "0.15", logs=prog.logs)
            elapsed = time.monotonic() - t0
            expect_eq(res, NULL_ARRAY, "BLPOP timeout", prog.logs())
            check(elapsed >= 0.12, f"BLPOP returned too quickly: {elapsed:.3f}s", prog.logs())
