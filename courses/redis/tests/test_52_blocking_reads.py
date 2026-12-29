"""Stage 52 — XREAD BLOCK <ms> waits for new entries and times out to null array."""
import threading
import time
from harness import expect_eq, server
from redis_helpers import NULL_ARRAY, RedisClient, free_port


def test_xread_blocking_with_timeout():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as reader, RedisClient(port) as writer:
            expect_eq(
                reader.cmd("XREAD", "BLOCK", "150", "STREAMS", "s", "0-0", logs=prog.logs),
                NULL_ARRAY,
                "XREAD BLOCK timeout",
                prog.logs(),
            )

            def add_later():
                time.sleep(0.08)
                writer.cmd("XADD", "s", "0-1", "k", "v", logs=prog.logs)

            threading.Thread(target=add_later, daemon=True).start()
            expect_eq(
                reader.cmd("XREAD", "BLOCK", "1000", "STREAMS", "s", "0-0", logs=prog.logs),
                [["s", [["0-1", ["k", "v"]]]]],
                "XREAD BLOCK wakeup",
                prog.logs(),
            )
