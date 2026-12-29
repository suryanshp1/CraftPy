"""Stage 33 — Master sends empty RDB file immediately after +FULLRESYNC."""
from harness import check, server
from redis_helpers import RedisClient, encode_command, free_port


def test_master_sends_empty_rdb():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.send_raw(encode_command("PSYNC", "?", "-1"))
            header = c.read_line(logs=prog.logs)
            check(header.startswith(b"+FULLRESYNC "), f"Expected FULLRESYNC, got {header!r}", prog.logs())
            rdb = c.read_rdb_bulk(logs=prog.logs)
            check(rdb.startswith(b"REDIS"), f"RDB payload missing REDIS magic: {rdb[:16]!r}", prog.logs())
            check(len(rdb) > 10, f"RDB payload unexpectedly short: {len(rdb)}", prog.logs())
