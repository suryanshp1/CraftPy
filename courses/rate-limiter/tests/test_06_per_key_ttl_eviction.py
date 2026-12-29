"""Stage 6 — Per-Key Isolation, Idle TTL Eviction & Stats."""

from harness import expect_eq
from rl_helpers import assert_decisions, parse_stats_output, run_sim


def test_per_key_isolation():
    out = run_sim(
        "token-bucket", "--capacity", 2, "--refill", 1,
        lines=[
            "0.0 alice",
            "0.0 alice",
            "0.0 bob",
            "0.0 alice",
            "0.0 bob",
            "0.0 bob",
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 1",
            "ALLOW 0",
            "ALLOW 1",
            "DENY 1.00",
            "ALLOW 0",
            "DENY 1.00",
        ],
        "per-key tenant isolation",
    )


def test_ttl_eviction_and_stats_json():
    raw = run_sim(
        "fixed-window", "--limit", 2, "--window", 10, "--ttl", 5, "--stats",
        lines=[
            "0.0 alice",
            "1.0 bob",
            "2.0 bob",
            "2.5 bob",   # denied
            "6.0 carol", # now - alice(0) = 6 > 5 -> evict alice; bob(2.5) stays (3.5 <= 5)
            "9.0 carol", # now - bob(2.5) = 6.5 > 5 -> evict bob
        ],
    )
    decisions, stats = parse_stats_output(raw)
    assert_decisions(
        decisions,
        [
            "ALLOW 1",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 7.50",
            "ALLOW 1",
            "ALLOW 0",
        ],
        "ttl eviction decisions",
    )
    expect_eq(
        stats,
        {"active_keys": 1, "evicted_keys": 2, "allowed": 5, "denied": 1},
        "STATS JSON object",
    )


def test_ttl_boundary_is_strictly_greater_than():
    raw = run_sim(
        "token-bucket", "--capacity", 2, "--refill", 0.1, "--ttl", 5, "--stats",
        lines=[
            "0.0 alice",
            "5.0 bob",    # 5 - 0 == 5 (NOT > 5) -> alice stays active
            "5.01 carol", # 5.01 - 0 > 5 -> alice evicted now
        ],
    )
    _, stats = parse_stats_output(raw)
    expect_eq(
        stats,
        {"active_keys": 2, "evicted_keys": 1, "allowed": 3, "denied": 0},
        "TTL strict boundary stats",
    )
