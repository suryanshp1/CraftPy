"""Stage 7 — Thread-safe HTTP 429 Middleware Server."""

from concurrent.futures import ThreadPoolExecutor
import time

from harness import check, expect_eq, free_port, server
from rl_helpers import http_request


def test_http_200_429_headers_and_api_key_isolation():
    port = free_port()
    with server(
        "serve", "--port", port, "--algo", "token-bucket", "--capacity", 2, "--refill", 0.5,
        port=port,
    ) as prog:
        s1, h1, b1 = http_request(port, "/items", headers={"X-API-Key": "alpha"})
        expect_eq(s1, 200, "first request status", prog.logs())
        expect_eq(h1.get("x-ratelimit-limit"), "2", "X-RateLimit-Limit", prog.logs())
        expect_eq(h1.get("x-ratelimit-remaining"), "1", "X-RateLimit-Remaining", prog.logs())
        expect_eq(b1, {"ok": True, "path": "/items", "key": "alpha", "cost": 1}, "200 body", prog.logs())

        s2, h2, _ = http_request(port, "/items", headers={"X-API-Key": "alpha"})
        expect_eq(s2, 200, "second request status", prog.logs())
        expect_eq(h2.get("x-ratelimit-remaining"), "0", "second remaining", prog.logs())

        s3, h3, b3 = http_request(port, "/items", headers={"X-API-Key": "alpha"})
        expect_eq(s3, 429, "third request status", prog.logs())
        expect_eq(h3.get("x-ratelimit-limit"), "2", "429 X-RateLimit-Limit", prog.logs())
        expect_eq(h3.get("x-ratelimit-remaining"), "0", "429 X-RateLimit-Remaining", prog.logs())
        retry_hdr = h3.get("retry-after", "")
        check(retry_hdr.isdigit() and int(retry_hdr) >= 1, f"Retry-After must be integer >= 1, got {retry_hdr!r}", prog.logs())
        expect_eq(b3.get("error"), "rate_limited", "429 error field", prog.logs())
        check(isinstance(b3.get("retry_after"), (int, float)) and b3["retry_after"] > 0, f"retry_after must be positive float, got {b3!r}", prog.logs())

        # Different API key must have its own full bucket.
        s_beta, h_beta, b_beta = http_request(port, "/items", headers={"X-API-Key": "beta"})
        expect_eq(s_beta, 200, "beta key status", prog.logs())
        expect_eq(b_beta.get("key"), "beta", "beta key echo", prog.logs())
        expect_eq(h_beta.get("x-ratelimit-remaining"), "1", "beta remaining", prog.logs())

        # Missing X-API-Key falls back to client IP (127.0.0.1).
        s_ip, _, b_ip = http_request(port, "/items")
        expect_eq(s_ip, 200, "IP fallback status", prog.logs())
        expect_eq(b_ip.get("key"), "127.0.0.1", "IP fallback key", prog.logs())

        # Wait slightly over 2s for 1 token to refill at 0.5 tok/s -> alpha allowed again.
        time.sleep(2.15)
        s_refill, _, _ = http_request(port, "/items", headers={"X-API-Key": "alpha"})
        expect_eq(s_refill, 200, "refilled request status", prog.logs())


def test_concurrent_requests_respect_limit_atomically():
    port = free_port()
    with server(
        "serve", "--port", port, "--algo", "fixed-window", "--limit", 5, "--window", 30,
        port=port,
    ) as prog:
        def hit(_i: int) -> int:
            status, _, _ = http_request(port, "/work", headers={"X-API-Key": "burst-client"})
            return status

        with ThreadPoolExecutor(max_workers=12) as pool:
            statuses = list(pool.map(hit, range(20)))

        allowed = statuses.count(200)
        denied = statuses.count(429)
        expect_eq(allowed, 5, "exact concurrent 200 count", prog.logs())
        expect_eq(denied, 15, "exact concurrent 429 count", prog.logs())
