"""Stage 2 — Sliding Window Log."""

from rl_helpers import assert_decisions, run_sim


def test_eliminates_fixed_window_boundary_burst():
    # Two requests right before t=10 must still block requests at t=10.0 and t=10.5.
    out = run_sim(
        "sliding-window-log", "--limit", 2, "--window", 10,
        lines=[
            "8.0 alice",
            "9.5 alice",
            "10.0 alice",
            "17.9 alice",
            "18.0 alice",
            "19.4 alice",
            "19.5 alice",
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 1",
            "ALLOW 0",
            "DENY 8.00",
            "DENY 0.10",
            "ALLOW 0",
            "DENY 0.10",
            "ALLOW 0",
        ],
        "sliding-window-log boundary burst prevention",
    )


def test_exact_expiry_releases_oldest_slot():
    out = run_sim(
        "sliding-window-log", "--limit", 3, "--window", 5,
        lines=[
            "0.0 bob",
            "1.0 bob",
            "2.0 bob",
            "3.0 bob",
            "5.0 bob",
            "5.5 bob",
            "6.0 bob",
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 2",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 2.00",
            "ALLOW 0",
            "DENY 0.50",
            "ALLOW 0",
        ],
        "sliding-window-log exact expiry",
    )
