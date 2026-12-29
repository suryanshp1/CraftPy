"""Stage 2 — Proxy web requests: forward HTTP methods, queries, headers and bodies."""

import json

from fw_helpers import MockUpstream, UpstreamResponse, firewall, http_request, parse_json_body
from harness import check, expect_eq


def test_proxy_get_with_query_and_custom_header():
    with MockUpstream() as upstream:
        with firewall(upstream.url) as (port, prog):
            status, headers, body = http_request(
                port,
                "GET",
                "/api/items?page=2&sort=name",
                headers={"X-Client-Demo": "hello-waf"},
                logs=prog.logs,
            )
            expect_eq(status, 200, "proxied GET status", prog.logs())
            data = parse_json_body(body, prog.logs)
            expect_eq(data["method"], "GET", "forwarded method", prog.logs())
            expect_eq(data["path"], "/api/items?page=2&sort=name", "forwarded path+query", prog.logs())
            expect_eq(data["headers"].get("x-client-demo"), "hello-waf", "forwarded header", prog.logs())


def test_proxy_post_preserves_body_and_upstream_status():
    def handler(req):
        if req.path == "/api/echo" and req.method == "POST":
            return UpstreamResponse(
                status=201,
                body=req.body,
                headers={"Content-Type": "application/json", "X-Upstream-Tag": "origin-1"},
            )
        if req.path == "/old":
            return UpstreamResponse(
                status=302,
                body=b"",
                headers={"Location": "http://example.com/new"},
            )
        return UpstreamResponse(status=404, body=b"not found", headers={"Content-Type": "text/plain"})

    with MockUpstream(handler) as upstream:
        with firewall(upstream.url) as (port, prog):
            payload = json.dumps({"message": "safe payload", "count": 3}).encode("utf-8")
            status, headers, body = http_request(
                port,
                "POST",
                "/api/echo",
                headers={"Content-Type": "application/json"},
                body=payload,
                logs=prog.logs,
            )
            expect_eq(status, 201, "proxied POST status", prog.logs())
            expect_eq(body, payload, "proxied POST body", prog.logs())
            expect_eq(headers.get("x-upstream-tag"), "origin-1", "upstream response header", prog.logs())

            r_status, r_headers, _ = http_request(port, "GET", "/old", logs=prog.logs)
            expect_eq(r_status, 302, "redirect status should not be followed by proxy", prog.logs())
            check(
                r_headers.get("location") == "http://example.com/new",
                f"Expected Location header to be preserved, got {r_headers}",
                prog.logs(),
            )
