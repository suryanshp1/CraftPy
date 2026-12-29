"""Stage 115 — GEODIST computes Haversine distance in m, km, mi, or ft."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, free_port


def test_geodist():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("GEOADD", "places", "13.361389", "38.115556", "Palermo", "15.087269", "37.502669", "Catania", logs=prog.logs)
            d_km = float(c.cmd("GEODIST", "places", "Palermo", "Catania", "km", logs=prog.logs))
            check(abs(d_km - 166.2742) < 0.05, f"Unexpected km distance: {d_km}", prog.logs())
            expect_eq(c.cmd("GEODIST", "places", "Palermo", "Missing", "km", logs=prog.logs), None, "missing member", prog.logs())
