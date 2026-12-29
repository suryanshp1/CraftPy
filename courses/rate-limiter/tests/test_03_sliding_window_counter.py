"""Stage 3 — Sliding Window Counter."""

from rl_helpers import assert_decisions, run_sim


def test_weighted_previous_window_overlap():
    # Window 0 [0,10): 10 requests -> curr_count=10.
    # At t=12 (window 1, elapsed=2): overlap weight = 1 - 2/10 = 0.8 -> est = 8.0.
    lines = [f"{i * 0.5:.1f} alice" for i in range(10)]
    lines += [
        "12.0 alice",  # est 8 + 1 = 9 <= 10 -> ALLOW 1
        "12.0 alice",  # est 9 + 1 = 10 <= 10 -> ALLOW 0
        "12.0 alice",  # est 10 + 1 = 11 > 10 -> DENY (needs weight 0.7 -> t=13.0 -> retry 1.00)
        "13.0 alice",  # weight 0.7 -> est = 7 + 2 = 9, +1 = 10 -> ALLOW 0
        "13.5 alice",  # weight 0.65 -> est = 6.5 + 3 = 9.5, +1 = 10.5 > 10 -> DENY (weight 0.6 -> t=14.0 -> 0.50)
    ]
    out = run_sim("sliding-window-counter", "--limit", 10, "--window", 10, lines=lines)
    expected = [f"ALLOW {9 - i}" for i in range(10)] + [
        "ALLOW 1",
        "ALLOW 0",
        "DENY 1.00",
        "ALLOW 0",
        "DENY 0.50",
    ]
    assert_decisions(out, expected, "sliding-window-counter weighted overlap")


def test_skips_inactive_window_completely():
    # After skipping >1 full window (t=0 -> t=25), prev window count is 0.
    out = run_sim(
        "sliding-window-counter", "--limit", 2, "--window", 10,
        lines=[
            "0.0 carol",
            "1.0 carol",
            "25.0 carol",
            "25.1 carol",
            "25.2 carol",
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 1",
            "ALLOW 0",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 4.80",
        ],
        "sliding-window-counter inactive window gap",
    )
