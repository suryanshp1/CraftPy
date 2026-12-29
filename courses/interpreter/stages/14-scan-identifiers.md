---
order: 14
id: scan-identifiers
title: "Scanning: Identifiers"
difficulty: hard
extension: base
estimate: 15
concepts:
  - identifiers
  - maximal munch
test: test_14_scan_identifiers.py
hints:
  - Numbers starting with digits are already handled before identifiers, so `123abc` scans as
    `NUMBER 123 123.0` then `IDENTIFIER abc null`.
  - Inspect `tests/test_14_scan_identifiers.py` and run `python -m app.main tokenize example.lox` on
    the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`, or `70`).
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: How should the scanner distinguish the keyword `orchid` from the keyword `or`?
  options:
    - Emit `OR` whenever input starts with `"or"`
    - Scan the full alphanumeric identifier first (`"orchid"`), THEN look it up in the reserved
      keyword map
    - Reject identifiers starting with keywords
  answer: 1
  explanation: Maximal munch consumes the entire identifier before keyword lookup, so `"orchid"` stays
    an `IDENTIFIER`.
---

Scan identifiers starting with an ASCII letter or underscore followed by letters, digits, or underscores.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Identifiers**.

### What you need to know

This stage focuses on **identifiers**, **maximal munch**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `identifiers`.

## Step by step

1. Define `is_alpha(c)` as `a-z`, `A-Z`, or `_` and `is_alphanumeric(c)` as `is_alpha(c)` or `0-9`.
2. Consume characters while `is_alphanumeric(peek())` is true.
3. Emit `IDENTIFIER <lexeme> null`.

## Example

Input (`example.lox`):

```lox
foo bar _hello123
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
IDENTIFIER foo null
IDENTIFIER bar null
IDENTIFIER _hello123 null
EOF  null
```

## Run the tests

```bash
python tester.py --only 14
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 14
python tester.py 14
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
