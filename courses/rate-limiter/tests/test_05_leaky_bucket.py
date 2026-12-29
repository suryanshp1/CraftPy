"""Stage 5 — Leaky Bucket."""

from rl_helpers import assert_decisions, run_sim


def test_overflow_and_constant_leak():
    out = run_sim(
        "leaky-bucket", "--capacity", 3, "--rate", 1,
        lines=[
            "0.0 alice",  # level 0 -> 1, rem 2
            "0.0 alice",  # level 1 -> 2, rem 1
            "0.0 alice",  # level 2 -> 3, rem 0
            "0.0 alice",  # 3+1 > 3 -> DENY 1.00
            "0.4 alice",  # level 2.6, 2.6+1=3.6 > 3 -> DENY 0.60
            "1.0 alice",  # level 2.0, 2.0+1=3.0 -> ALLOW 0
            "10.0 alice", # leaked to 0.0 -> 1.0, rem 2
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 2",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 1.00",
            "DENY 0.60",
            "ALLOW 0",
            "ALLOW 2",
        ],
        "leaky-bucket overflow and leak",
    )


def test_level_never_goes_below_zero():
    out = run_sim(
        "leaky-bucket", "--capacity", 2, "--rate", 5,
        lines=[
            "0.0 bob",
            "50.0 bob",
            "50.0 bob",
            "50.0 bob",
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 1",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 0.20",
        ],
        "leaky-bucket floor at zero",
    )
