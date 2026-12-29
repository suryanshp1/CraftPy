"""Stage 9 — Compression headers: advertise gzip only when the client accepts it."""
from harness import server, check
from http_helpers import PORT, request, expect_status, expect_header


def test_gzip_header_when_accepted():
    with server(port=PORT) as prog:
        resp = request("GET", "/echo/abc", headers={"Accept-Encoding": "gzip"}, logs=prog.logs)
        expect_status(resp, 200, "OK", logs=prog.logs)
        expect_header(resp, "Content-Encoding", "gzip", logs=prog.logs)
        expect_header(resp, "Content-Type", "text/plain", logs=prog.logs)


def test_no_header_for_unknown_encoding():
    with server(port=PORT) as prog:
        resp = request("GET", "/echo/abc", headers={"Accept-Encoding": "invalid-encoding"}, logs=prog.logs)
        expect_status(resp, 200, "OK", logs=prog.logs)
        check(resp.header("Content-Encoding") is None,
              f"Content-Encoding must be absent for unsupported encodings, got {resp.header('Content-Encoding')!r}",
              prog.logs())
