"""Stage 109 — Respond to GEOADD returning count of added members."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_geoadd_response():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(
                c.cmd("GEOADD", "places", "13.361389", "38.115556", "Palermo", logs=prog.logs),
                1,
                "GEOADD Palermo",
                prog.logs(),
            )
