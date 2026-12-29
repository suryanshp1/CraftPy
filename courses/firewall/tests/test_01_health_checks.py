"""Stage 1 — Respond to health checks: GET /__health returns 200 OK JSON."""

from fw_helpers import MockUpstream, firewall, http_request, parse_json_body
from harness import expect_eq


def test_health_endpoint_returns_200_ok():
    with MockUpstream() as upstream:
        with firewall(upstream.url) as (port, prog):
            status, headers, body = http_request(port, "GET", "/__health", logs=prog.logs)
            expect_eq(status, 200, "status code for GET /__health", prog.logs())
            ct = headers.get("content-type", "")
            assert "application/json" in ct.lower(), f"Expected JSON Content-Type, got {ct!r}\n{prog.logs()}"
            data = parse_json_body(body, prog.logs)
            expect_eq(data.get("status"), "ok", "health JSON 'status' field", prog.logs())
            expect_eq(upstream.request_count, 0, "upstream hits for /__health", prog.logs())
