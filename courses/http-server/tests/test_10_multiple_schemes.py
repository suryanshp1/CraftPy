"""Stage 10 — Multiple compression schemes in Accept-Encoding."""
from harness import server, check
from http_helpers import PORT, request, expect_header


def test_gzip_among_several():
    with server(port=PORT) as prog:
        resp = request("GET", "/echo/xyz", headers={"Accept-Encoding": "invalid-1, gzip, invalid-2"}, logs=prog.logs)
        expect_header(resp, "Content-Encoding", "gzip", logs=prog.logs)


def test_none_supported():
    with server(port=PORT) as prog:
        resp = request("GET", "/echo/xyz", headers={"Accept-Encoding": "invalid-1, invalid-2"}, logs=prog.logs)
        check(resp.header("Content-Encoding") is None,
              "Content-Encoding must be absent when none of the listed encodings is supported.", prog.logs())
