"""Stage 116 — GEOSEARCH FROMLONLAT ... BYRADIUS returns members within radius."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_geosearch_byradius():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("GEOADD", "places", "13.361389", "38.115556", "Palermo", "15.087269", "37.502669", "Catania", logs=prog.logs)
            res = sorted(c.cmd("GEOSEARCH", "places", "FROMLONLAT", "15", "37", "BYRADIUS", "100", "km", logs=prog.logs))
            expect_eq(res, ["Catania"], "100km radius", prog.logs())
            res2 = sorted(c.cmd("GEOSEARCH", "places", "FROMLONLAT", "15", "37", "BYRADIUS", "200", "km", logs=prog.logs))
            expect_eq(res2, ["Catania", "Palermo"], "200km radius", prog.logs())
