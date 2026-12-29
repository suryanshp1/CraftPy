"""Stage 40 — WAIT returns connected replica count when no write commands were sent."""
from harness import expect_eq, server
from redis_helpers import RedisClient, encode_command, free_port


def test_wait_no_commands():
    port = free_port()
    with server("--port", port, port=port) as prog:
        r1, r2 = RedisClient(port), RedisClient(port)
        try:
            for idx, r in enumerate((r1, r2)):
                r.cmd("REPLCONF", "listening-port", str(6380 + idx), logs=prog.logs)
                r.send_raw(encode_command("PSYNC", "?", "-1"))
                r.read_line(logs=prog.logs)
                r.read_rdb_bulk(logs=prog.logs)
            with RedisClient(port) as client:
                expect_eq(client.cmd("WAIT", "2", "300", logs=prog.logs), 2, "WAIT with 2 idle replicas", prog.logs())
        finally:
            r1.close()
            r2.close()
