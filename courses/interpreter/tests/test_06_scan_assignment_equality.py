"""Stage 6 — Scanning: Assignment & equality Operators (base)."""
from lox_helpers import expect_tokens


def test_assignment_and_equality():
    expect_tokens("={===}", [
        "EQUAL = null",
        "LEFT_BRACE { null",
        "EQUAL_EQUAL == null",
        "EQUAL = null",
        "RIGHT_BRACE } null",
        "EOF  null",
    ])
    expect_tokens("== = ===", [
        "EQUAL_EQUAL == null",
        "EQUAL = null",
        "EQUAL_EQUAL == null",
        "EQUAL = null",
        "EOF  null",
    ])
