---
order: 4
id: scan-single-char-tokens
title: "Scanning: Other single-character tokens"
difficulty: medium
extension: base
estimate: 15
concepts:
  - punctuation tokens
  - operators
test: test_04_scan_single_char_tokens.py
hints:
  - "Double-check the exact token names: `COMMA`, `DOT`, `MINUS`, `PLUS`, `SEMICOLON`, `STAR`."
  - Inspect `tests/test_04_scan_single_char_tokens.py` and run `python -m app.main tokenize
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: What makes a token like `+`, `*`, or `;` safe to emit immediately without lookahead?
  options:
    - None of them starts a longer multi-character operator in Lox
    - They only appear at the end of a file
    - Whitespace always surrounds them
  answer: 0
  explanation: Because Lox has no `+=` or `**` operators, single characters like `+` and `*` are
    unambiguous on sight.
---

Add the remaining single-character tokens: `,`, `.`, `-`, `+`, `;`, and `*`.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Other single-character tokens**.

### What you need to know

This stage focuses on **punctuation tokens**, **operators**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `other single char tokens`.

## Step by step

1. Map `,` to `COMMA`, `.` to `DOT`, `-` to `MINUS`, `+` to `PLUS`, `;` to `SEMICOLON`, and `*` to `STAR`.
2. Keep `/` for a later stage where you handle division and `//` comments together.

## Example

Input (`example.lox`):

```lox
({*.,+*})
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
LEFT_PAREN ( null
LEFT_BRACE { null
STAR * null
DOT . null
COMMA , null
PLUS + null
STAR * null
RIGHT_BRACE } null
RIGHT_PAREN ) null
EOF  null
```

## Run the tests

```bash
python tester.py --only 4
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 4
python tester.py 4
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
