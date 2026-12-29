"""Stage 111 — GEOADD stores the location inside a sorted set."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_geo_store_location():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("GEOADD", "places", "13.361389", "38.115556", "Palermo", logs=prog.logs)
            expect_eq(c.cmd("TYPE", "places", logs=prog.logs), "zset", "backed by zset", prog.logs())
            expect_eq(c.cmd("ZRANGE", "places", "0", "-1", logs=prog.logs), ["Palermo"], "member in zset", prog.logs())
