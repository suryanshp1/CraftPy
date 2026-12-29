"""Stage 35 — Master propagates write commands to multiple replicas."""
from harness import expect_eq, server
from redis_helpers import RedisClient, encode_command, free_port


def test_multi_replica_propagation():
    port = free_port()
    with server("--port", port, port=port) as prog:
        replicas = [RedisClient(port), RedisClient(port)]
        try:
            for idx, r in enumerate(replicas):
                r.cmd("REPLCONF", "listening-port", str(6380 + idx), logs=prog.logs)
                r.cmd("REPLCONF", "capa", "psync2", logs=prog.logs)
                r.send_raw(encode_command("PSYNC", "?", "-1"))
                r.read_line(logs=prog.logs)
                r.read_rdb_bulk(logs=prog.logs)

            with RedisClient(port) as client:
                client.cmd("SET", "k", "v", logs=prog.logs)
            for idx, r in enumerate(replicas):
                expect_eq(r.read_resp(logs=prog.logs), ["SET", "k", "v"], f"replica {idx} cmd", prog.logs())
        finally:
            for r in replicas:
                r.close()
