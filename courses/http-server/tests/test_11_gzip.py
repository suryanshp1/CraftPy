"""Stage 11 — Gzip compression: actually compress the body."""
import random

from harness import server, expect_eq
from http_helpers import PORT, request, expect_status, expect_header, gunzip


def test_body_is_gzipped():
    word = random.choice(["strawberry", "pineapple", "blueberry", "raspberry"]) * 3
    with server(port=PORT) as prog:
        resp = request("GET", f"/echo/{word}", headers={"Accept-Encoding": "gzip"}, logs=prog.logs)
        expect_status(resp, 200, "OK", logs=prog.logs)
        expect_header(resp, "Content-Encoding", "gzip", logs=prog.logs)
        expect_header(resp, "Content-Length", str(len(resp.body)), logs=prog.logs)
        expect_eq(gunzip(resp.body, logs=prog.logs), word.encode(), "decompressed body", logs=prog.logs())
