"""Stage 8 — Weighted Cost Accounting & Path Rules."""

import json
from pathlib import Path
import tempfile

from harness import expect_eq, free_port, server
from rl_helpers import assert_decisions, http_request, run_sim


def _write_rules(tmpdir: Path, rules: dict) -> Path:
    path = tmpdir / "rules.json"
    path.write_text(json.dumps(rules), encoding="utf-8")
    return path


def test_sim_weighted_costs_atomic_no_partial_drain():
    out = run_sim(
        "token-bucket", "--capacity", 10, "--refill", 1,
        lines=[
            "0.0 alice 3",  # 10 -> 7
            "0.0 alice 5",  # 7 -> 2
            "0.0 alice 4",  # need 4, have 2 -> DENY (deficit 2 / 1 = 2.00), tokens STAY 2!
            "0.0 alice 0",  # exempt cost 0 -> ALLOW 2 (no drain)
            "0.0 alice 2",  # still has 2 -> ALLOW 0!
            "0.0 alice 1",  # now 0 -> DENY 1.00
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 7",
            "ALLOW 2",
            "DENY 2.00",
            "ALLOW 2",
            "ALLOW 0",
            "DENY 1.00",
        ],
        "weighted token-bucket atomic check",
    )


def test_sim_rules_file_with_paths():
    with tempfile.TemporaryDirectory() as td:
        rules_path = _write_rules(
            Path(td),
            {
                "default_cost": 1,
                "paths": {"/health": 0, "/search": 3, "/export": 5},
            },
        )
        out = run_sim(
            "token-bucket", "--capacity", 6, "--refill", 0.5, "--rules", rules_path,
            lines=[
                "0.0 alice /health",  # 0 cost -> ALLOW 6
                "0.0 alice /export",  # 5 cost -> ALLOW 1
                "0.0 alice /search",  # 3 cost, only 1 left -> DENY 4.00
                "0.0 alice /health",  # still exempt -> ALLOW 1
                "0.0 alice /other",   # default_cost 1 -> ALLOW 0
            ],
        )
        assert_decisions(
            out,
            [
                "ALLOW 6",
                "ALLOW 1",
                "DENY 4.00",
                "ALLOW 1",
                "ALLOW 0",
            ],
            "sim --rules path cost resolution",
        )


def test_serve_weighted_rules_exempt_health_and_atomic_deny():
    with tempfile.TemporaryDirectory() as td:
        rules_path = _write_rules(
            Path(td),
            {
                "default_cost": 1,
                "paths": {
                    "/health": 0,
                    "/search": 3,
                    "/export": 5,
                },
            },
        )
        port = free_port()
        with server(
            "serve",
            "--port", port,
            "--algo", "token-bucket",
            "--capacity", 6,
            "--refill", 0.01,
            "--rules", rules_path,
            port=port,
        ) as prog:
            # /export costs 5 -> leaves 1.
            s1, h1, b1 = http_request(port, "/export?format=csv", headers={"X-API-Key": "tenant-1"})
            expect_eq(s1, 200, "/export status", prog.logs())
            expect_eq(b1.get("cost"), 5, "/export cost", prog.logs())
            expect_eq(b1.get("path"), "/export", "/export normalized path", prog.logs())
            expect_eq(h1.get("x-ratelimit-remaining"), "1", "remaining after /export", prog.logs())

            # /search costs 3 > 1 -> 429 without draining the remaining 1 token.
            s2, h2, _ = http_request(port, "/search", headers={"X-API-Key": "tenant-1"})
            expect_eq(s2, 429, "/search denied status", prog.logs())
            expect_eq(h2.get("x-ratelimit-remaining"), "0", "429 remaining header", prog.logs())

            # /health costs 0 -> always 200 even after a 429, and keeps remaining at 1.
            s3, h3, b3 = http_request(port, "/health", headers={"X-API-Key": "tenant-1"})
            expect_eq(s3, 200, "/health exempt status", prog.logs())
            expect_eq(b3.get("cost"), 0, "/health cost", prog.logs())
            expect_eq(h3.get("x-ratelimit-remaining"), "1", "/health leaves remaining untouched", prog.logs())

            # Default path costs 1 -> consumes the untouched last token cleanly!
            s4, h4, b4 = http_request(port, "/profile", headers={"X-API-Key": "tenant-1"})
            expect_eq(s4, 200, "/profile consumes untouched token", prog.logs())
            expect_eq(b4.get("cost"), 1, "/profile default cost", prog.logs())
            expect_eq(h4.get("x-ratelimit-remaining"), "0", "remaining after /profile", prog.logs())

            # Now even /profile is 429, while /health stays 200.
            s5, _, _ = http_request(port, "/profile", headers={"X-API-Key": "tenant-1"})
            expect_eq(s5, 429, "second /profile denied", prog.logs())
            s6, _, _ = http_request(port, "/health", headers={"X-API-Key": "tenant-1"})
            expect_eq(s6, 200, "/health still 200 when bucket empty", prog.logs())
