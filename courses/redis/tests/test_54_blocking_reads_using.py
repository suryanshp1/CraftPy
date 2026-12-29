"""Stage 54 — XREAD BLOCK with $ returns only entries added after the command arrived."""
import threading
import time
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_xread_blocking_dollar():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as reader, RedisClient(port) as writer:
            writer.cmd("XADD", "s", "0-1", "old", "1", logs=prog.logs)

            def add_later():
                time.sleep(0.1)
                writer.cmd("XADD", "s", "0-2", "new", "2", logs=prog.logs)

            threading.Thread(target=add_later, daemon=True).start()
            expect_eq(
                reader.cmd("XREAD", "BLOCK", "1000", "STREAMS", "s", "$", logs=prog.logs),
                [["s", [["0-2", ["new", "2"]]]]],
                "XREAD BLOCK $",
                prog.logs(),
            )
