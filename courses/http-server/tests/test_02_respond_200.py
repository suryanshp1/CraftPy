"""Stage 2 — Respond with 200."""
from harness import server
from http_helpers import PORT, request, expect_status


def test_responds_with_200():
    with server(port=PORT) as prog:
        resp = request("GET", "/", logs=prog.logs)
        expect_status(resp, 200, "OK", logs=prog.logs)
