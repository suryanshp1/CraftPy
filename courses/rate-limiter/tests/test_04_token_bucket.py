"""Stage 4 — Token Bucket."""

from rl_helpers import assert_decisions, run_sim


def test_burst_depletion_and_continuous_refill():
    out = run_sim(
        "token-bucket", "--capacity", 3, "--refill", 2,
        lines=[
            "0.0 alice",   # 3 -> 2
            "0.0 alice",   # 2 -> 1
            "0.0 alice",   # 1 -> 0
            "0.0 alice",   # need 1, have 0 -> DENY 0.50
            "0.25 alice",  # refilled 0.5, need 1 -> DENY 0.25
            "0.5 alice",   # refilled +0.5 = 1.0 -> ALLOW 0
            "10.0 alice",  # capped at capacity 3 -> ALLOW 2
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 2",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 0.50",
            "DENY 0.25",
            "ALLOW 0",
            "ALLOW 2",
        ],
        "token-bucket burst and refill",
    )


def test_fractional_remaining_floors_to_int():
    out = run_sim(
        "token-bucket", "--capacity", 4, "--refill", 0.5,
        lines=[
            "0.0 bob",  # 4 -> 3
            "0.0 bob",  # 3 -> 2
            "0.0 bob",  # 2 -> 1
            "1.0 bob",  # 1 + 0.5 = 1.5 -> 0.5 -> floor = 0
            "1.5 bob",  # 0.5 + 0.25 = 0.75 -> DENY (deficit 0.25 / 0.5 = 0.50)
            "2.0 bob",  # 0.75 + 0.25 = 1.0 -> ALLOW 0
        ],
    )
    assert_decisions(
        out,
        [
            "ALLOW 3",
            "ALLOW 2",
            "ALLOW 1",
            "ALLOW 0",
            "DENY 0.50",
            "ALLOW 0",
        ],
        "token-bucket fractional tokens",
    )
