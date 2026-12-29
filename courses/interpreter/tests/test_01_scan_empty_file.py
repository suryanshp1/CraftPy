"""Stage 1 — Scanning: Empty file (base)."""
from lox_helpers import expect_tokens


def test_empty_file():
    expect_tokens("", ["EOF  null"])
