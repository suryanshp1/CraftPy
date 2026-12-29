"""Stage 113 — GEOPOS returns null array for missing members and placeholder/pair for present."""
from harness import check, expect_eq, server
from redis_helpers import NULL_ARRAY, RedisClient, free_port


def test_geopos_response():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("GEOADD", "places", "13.361389", "38.115556", "Palermo", logs=prog.logs)
            res = c.cmd("GEOPOS", "places", "Palermo", "NonExisting", logs=prog.logs)
            check(len(res) == 2 and isinstance(res[0], list) and len(res[0]) == 2, f"Invalid GEOPOS: {res!r}", prog.logs())
            expect_eq(res[1], NULL_ARRAY, "missing member in GEOPOS", prog.logs())
