"""Stage 27 — INFO replication includes master_replid and master_repl_offset:0."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, free_port


def test_initial_replid_and_offset():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            info = c.cmd("INFO", "replication", logs=prog.logs)
            kv = dict(line.split(":", 1) for line in info.splitlines() if ":" in line)
            check("master_replid" in kv and len(kv["master_replid"]) == 40, f"Invalid master_replid: {kv}", prog.logs())
            expect_eq(kv.get("master_repl_offset"), "0", "initial master_repl_offset", prog.logs())
