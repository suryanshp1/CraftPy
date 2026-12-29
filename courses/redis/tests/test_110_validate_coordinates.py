"""Stage 110 — GEOADD rejects out-of-range WGS84 longitude/latitude pairs."""
from harness import check, server
from redis_helpers import RedisClient, RespError, free_port


def test_geoadd_validate_coords():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            for lon, lat in (("181", "0"), ("-181", "0"), ("0", "85.1"), ("0", "-86")):
                res = c.cmd("GEOADD", "p", lon, lat, "bad", logs=prog.logs)
                check(isinstance(res, RespError) and "invalid longitude,latitude" in res.message, f"Expected coord error for {lon},{lat}, got {res!r}", prog.logs())
