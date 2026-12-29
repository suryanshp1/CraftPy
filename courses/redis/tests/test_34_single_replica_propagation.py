"""Stage 34 — Master propagates write commands to a single connected replica."""
from harness import expect_eq, server
from redis_helpers import RedisClient, encode_command, free_port


def test_single_replica_propagation():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as replica, RedisClient(port) as client:
            replica.cmd("REPLCONF", "listening-port", "6380", logs=prog.logs)
            replica.cmd("REPLCONF", "capa", "psync2", logs=prog.logs)
            replica.send_raw(encode_command("PSYNC", "?", "-1"))
            replica.read_line(logs=prog.logs)
            replica.read_rdb_bulk(logs=prog.logs)

            expect_eq(client.cmd("SET", "foo", "1", logs=prog.logs), "OK", "SET foo", prog.logs())
            expect_eq(client.cmd("SET", "bar", "2", logs=prog.logs), "OK", "SET bar", prog.logs())
            expect_eq(replica.read_resp(logs=prog.logs), ["SET", "foo", "1"], "propagated SET foo", prog.logs())
            expect_eq(replica.read_resp(logs=prog.logs), ["SET", "bar", "2"], "propagated SET bar", prog.logs())
