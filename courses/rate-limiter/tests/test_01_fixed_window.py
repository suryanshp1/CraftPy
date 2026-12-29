"""Stage 1 — Fixed Window Counter."""

from rl_helpers import assert_decisions, run_sim


def test_allows_up_to_limit_then_denies_with_retry_after():
    out = run_sim(
        "fixed-window", "--limit", 3, "--window", 10,
        lines=[
            "0.0 alice",
            "1.5 alice",
            "2.0 alice",
            "2.5 alice",
            "9.0 alice",
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 2",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 7.50",
            "DENY 1.00",
        ],
        "fixed-window allow/deny decisions",
    )


def test_resets_cleanly_at_window_boundary():
    out = run_sim(
        "fixed-window", "--limit", 2, "--window", 10,
        lines=[
            "8.0 alice",
            "9.9 alice",
            "9.95 alice",
            "10.0 alice",
            "10.1 alice",
            "10.2 alice",
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 1",
            "ALLOW 0",
            "DENY 0.05",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 9.80",
        ],
        "fixed-window boundary reset (and classic boundary burst)",
    )


def test_ignores_blank_lines():
    out = run_sim(
        "fixed-window", "--limit", 1, "--window", 5,
        lines=[
            "",
            "0.0 bob",
            "   ",
            "1.0 bob",
            "5.0 bob",
            "",
        ],
    )
    assert_decisions(out, ["ALLOW 0", "DENY 4.00", "ALLOW 0"], "fixed-window blank lines")
