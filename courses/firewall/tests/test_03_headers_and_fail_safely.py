"""Stage 3 — Clean up headers and fail safely."""

from fw_helpers import MockUpstream, UpstreamResponse, firewall, http_request, parse_json_body
from harness import check, expect_eq, free_port


def test_strips_hop_by_hop_and_sets_x_forwarded_for():
    def handler(req):
        return UpstreamResponse(
            status=200,
            body=__import__("json").dumps({"headers": req.headers}).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Keep-Alive": "timeout=5",
                "Proxy-Authenticate": "Basic",
                "Connection": "X-Resp-Hop",
                "X-Resp-Hop": "secret-hop",
            },
        )

    with MockUpstream(handler) as upstream:
        with firewall(upstream.url) as (port, prog):
            status, resp_headers, body = http_request(
                port,
                "GET",
                "/api/whoami",
                headers={
                    "Proxy-Authorization": "Basic abc123",
                    "Connection": "X-Custom-Hop",
                    "X-Custom-Hop": "drop-me",
                    "X-Keep-Me": "yes",
                },
                logs=prog.logs,
            )
            expect_eq(status, 200, "status", prog.logs())
            data = parse_json_body(body, prog.logs)
            seen = data["headers"]
            check("proxy-authorization" not in seen, "Proxy-Authorization must be stripped before upstream", prog.logs())
            check("x-custom-hop" not in seen, "Header listed in Connection must be stripped before upstream", prog.logs())
            expect_eq(seen.get("x-keep-me"), "yes", "normal header preserved", prog.logs())
            xff = seen.get("x-forwarded-for", "")
            check("127.0.0.1" in xff, f"Expected X-Forwarded-For to include client IP 127.0.0.1, got {xff!r}", prog.logs())
            check("keep-alive" not in resp_headers, "Keep-Alive must be stripped from response", prog.logs())
            check("proxy-authenticate" not in resp_headers, "Proxy-Authenticate must be stripped from response", prog.logs())
            check("x-resp-hop" not in resp_headers, "Header listed in response Connection must be stripped", prog.logs())


def test_appends_existing_x_forwarded_for():
    with MockUpstream() as upstream:
        with firewall(upstream.url) as (port, prog):
            status, _, body = http_request(
                port,
                "GET",
                "/api/ip",
                headers={"X-Forwarded-For": "203.0.113.9"},
                logs=prog.logs,
            )
            expect_eq(status, 200, "status", prog.logs())
            data = parse_json_body(body, prog.logs)
            xff = data["headers"].get("x-forwarded-for", "")
            check(
                "203.0.113.9" in xff and "127.0.0.1" in xff,
                f"Expected X-Forwarded-For to preserve existing IP and append 127.0.0.1, got {xff!r}",
                prog.logs(),
            )


def test_returns_502_when_upstream_is_down():
    dead_port = free_port()
    with firewall(f"http://127.0.0.1:{dead_port}") as (port, prog):
        status, _, body = http_request(port, "GET", "/api/hello", logs=prog.logs)
        expect_eq(status, 502, "status when upstream is unreachable", prog.logs())
        check(len(body) > 0, "Expected non-empty 502 response body", prog.logs())
