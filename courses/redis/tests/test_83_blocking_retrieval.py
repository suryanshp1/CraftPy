"""Stage 83 — BLPOP blocks until an element is pushed (FIFO fairness)."""
import threading
import time
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_blpop_blocking():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as r, RedisClient(port) as w:
            def push_later():
                time.sleep(0.1)
                w.cmd("RPUSH", "q", "job1", logs=prog.logs)

            threading.Thread(target=push_later, daemon=True).start()
            expect_eq(
                r.cmd("BLPOP", "q", "0", logs=prog.logs, timeout=3.0),
                ["q", "job1"],
                "BLPOP wakeup",
                prog.logs(),
            )
