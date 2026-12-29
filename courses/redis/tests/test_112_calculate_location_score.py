"""Stage 112 — GEOADD computes Redis-exact 52-bit geohash score."""
from harness import check, server
from redis_helpers import RedisClient, free_port


def test_geo_calculate_score():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("GEOADD", "places", "13.361389", "38.115556", "Palermo", logs=prog.logs)
            c.cmd("GEOADD", "places", "15.087269", "37.502669", "Catania", logs=prog.logs)
            s_p = int(float(c.cmd("ZSCORE", "places", "Palermo", logs=prog.logs)))
            s_c = int(float(c.cmd("ZSCORE", "places", "Catania", logs=prog.logs)))
            check(s_p == 3479099956230698, f"Expected Palermo score 3479099956230698, got {s_p}", prog.logs())
            check(s_c == 3479447370796909, f"Expected Catania score 3479447370796909, got {s_c}", prog.logs())
