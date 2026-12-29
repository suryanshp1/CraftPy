"""Stage 70 — Invalid Return (resolving-binding)."""
from lox_helpers import expect_run_error


def test_invalid_top_level_return():
    expect_run_error('return "bad";', 65, "top-level code")
    expect_run_error('if (true) { return; }', 65, "top-level code")
