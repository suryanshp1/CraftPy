"""Stage 14 — Scanning: Identifiers (base)."""
from lox_helpers import expect_tokens


def test_identifiers():
    expect_tokens("foo bar _hello 6az_9", [
        "IDENTIFIER foo null",
        "IDENTIFIER bar null",
        "IDENTIFIER _hello null",
        "NUMBER 6 6.0",
        "IDENTIFIER az_9 null",
        "EOF  null",
    ])
