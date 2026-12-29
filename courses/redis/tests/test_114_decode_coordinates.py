"""Stage 114 — GEOPOS decodes 52-bit geohash score back to accurate (lon, lat)."""
from harness import check, server
from redis_helpers import RedisClient, free_port


def test_geopos_decode_coordinates():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("GEOADD", "places", "13.361389", "38.115556", "Palermo", logs=prog.logs)
            [[lon_s, lat_s]] = c.cmd("GEOPOS", "places", "Palermo", logs=prog.logs)
            lon, lat = float(lon_s), float(lat_s)
            check(abs(lon - 13.361389) < 1e-4 and abs(lat - 38.115556) < 1e-4, f"Decoded coords inaccurate: {lon}, {lat}", prog.logs())
