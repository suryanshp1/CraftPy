"""Stage 5 — Read a header: GET /user-agent echoes the User-Agent header."""
import random

from harness import server, expect_eq
from http_helpers import PORT, request, expect_status, expect_header


def test_user_agent_is_echoed():
    agent = f"curl/{random.randint(7, 8)}.{random.randint(0, 99)}.{random.randint(0, 9)}"
    with server(port=PORT) as prog:
        resp = request("GET", "/user-agent", headers={"User-Agent": agent, "Accept": "*/*"}, logs=prog.logs)
        expect_status(resp, 200, "OK", logs=prog.logs)
        expect_header(resp, "Content-Type", "text/plain", logs=prog.logs)
        expect_header(resp, "Content-Length", str(len(agent)), logs=prog.logs)
        expect_eq(resp.body, agent.encode(), "body", logs=prog.logs())


def test_header_names_are_case_insensitive():
    with server(port=PORT) as prog:
        resp = request("GET", "/user-agent", headers={"user-agent": "lowercase/1.0"}, logs=prog.logs)
        expect_eq(resp.body, b"lowercase/1.0", "body (header names are case-insensitive)", logs=prog.logs())
