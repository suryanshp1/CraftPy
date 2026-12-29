"""Stage 4 — Respond with a body: GET /echo/{str}."""
import random

from harness import server, expect_eq
from http_helpers import PORT, request, expect_status, expect_header

WORDS = ["apple", "banana", "mango", "grape", "orange", "pear", "kiwi", "plum"]


def test_echo_returns_body():
    word = f"{random.choice(WORDS)}-{random.randint(10, 99)}"
    with server(port=PORT) as prog:
        resp = request("GET", f"/echo/{word}", logs=prog.logs)
        expect_status(resp, 200, "OK", logs=prog.logs)
        expect_header(resp, "Content-Type", "text/plain", logs=prog.logs)
        expect_header(resp, "Content-Length", str(len(word)), logs=prog.logs)
        expect_eq(resp.body, word.encode(), "body", logs=prog.logs())
