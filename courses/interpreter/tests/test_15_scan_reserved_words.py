"""Stage 15 — Scanning: Reserved words (base)."""
from lox_helpers import expect_tokens


def test_reserved_words():
    source = "and class else false for fun if nil or print return super this true var while orchard AND"
    expect_tokens(source, [
        "AND and null",
        "CLASS class null",
        "ELSE else null",
        "FALSE false null",
        "FOR for null",
        "FUN fun null",
        "IF if null",
        "NIL nil null",
        "OR or null",
        "PRINT print null",
        "RETURN return null",
        "SUPER super null",
        "THIS this null",
        "TRUE true null",
        "VAR var null",
        "WHILE while null",
        "IDENTIFIER orchard null",
        "IDENTIFIER AND null",
        "EOF  null",
    ])
