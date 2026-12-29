"""Stage 46 — XADD supports fully auto-generated IDs (*)."""
from harness import check, server
from redis_helpers import RedisClient, free_port


def test_full_auto_ids():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            id1 = c.cmd("XADD", "s", "*", "a", "1", logs=prog.logs)
            id2 = c.cmd("XADD", "s", "*", "a", "2", logs=prog.logs)
            p1 = tuple(map(int, id1.split("-")))
            p2 = tuple(map(int, id2.split("-")))
            check(p1[0] > 0 and p2 > p1, f"Expected strictly increasing epoch IDs, got {id1!r}, {id2!r}", prog.logs())
