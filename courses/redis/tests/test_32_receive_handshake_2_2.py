"""Stage 32 — Master responds +FULLRESYNC <replid> 0 to PSYNC ? -1."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, free_port


def test_master_receive_psync():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("REPLCONF", "listening-port", "6380", logs=prog.logs)
            c.cmd("REPLCONF", "capa", "psync2", logs=prog.logs)
            res = c.cmd("PSYNC", "?", "-1", logs=prog.logs)
            parts = res.split()
            expect_eq(parts[0], "FULLRESYNC", "PSYNC prefix", prog.logs())
            check(len(parts) == 3 and len(parts[1]) == 40 and parts[2] == "0", f"Invalid FULLRESYNC: {res!r}", prog.logs())
