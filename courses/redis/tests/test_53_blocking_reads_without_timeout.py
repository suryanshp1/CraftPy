"""Stage 53 — XREAD BLOCK 0 waits indefinitely until a new entry arrives."""
import threading
import time
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_xread_blocking_indefinite():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as reader, RedisClient(port) as writer:
            def add_later():
                time.sleep(0.12)
                writer.cmd("XADD", "s", "1-0", "msg", "hello", logs=prog.logs)

            threading.Thread(target=add_later, daemon=True).start()
            expect_eq(
                reader.cmd("XREAD", "BLOCK", "0", "STREAMS", "s", "0-0", logs=prog.logs, timeout=3.0),
                [["s", [["1-0", ["msg", "hello"]]]]],
                "XREAD BLOCK 0",
                prog.logs(),
            )
