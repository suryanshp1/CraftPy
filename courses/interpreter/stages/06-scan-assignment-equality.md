---
order: 6
id: scan-assignment-equality
title: "Scanning: Assignment & equality Operators"
difficulty: medium
extension: base
estimate: 15
concepts:
  - lookahead
  - maximal munch
  - two-char tokens
test: test_06_scan_assignment_equality.py
hints:
  - Always check for bounds before peeking at `source[current]`.
  - For `===`, the scanner consumes the first two as `EQUAL_EQUAL` and the third as `EQUAL` (maximal
    munch).
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: How does the scanner distinguish `=` (`EQUAL`) from `==` (`EQUAL_EQUAL`)?
  options:
    - It checks the previous token
    - It peeks 1 character ahead and consumes the second `=` if present (maximal munch)
    - It waits for the evaluator
  answer: 1
  explanation: One-character lookahead resolves two-character operators greedily so `==` never splits
    into two `=` tokens.
---

Distinguish `=` (`EQUAL`) from `==` (`EQUAL_EQUAL`) using one-character lookahead.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Assignment & equality Operators**.

### What you need to know

This stage focuses on **lookahead**, **maximal munch**, **two-char tokens**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `assignment and equality`.

## Step by step

1. Write a `match(expected)` helper that consumes the next character only if it equals `expected`.
2. When you see `=`, emit `EQUAL_EQUAL` if `match('=')` succeeds, else `EQUAL`.

## Example

Input (`example.lox`):

```lox
={===}
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
EQUAL = null
LEFT_BRACE { null
EQUAL_EQUAL == null
EQUAL = null
RIGHT_BRACE } null
EOF  null
```

## Run the tests

```bash
python tester.py --only 6
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 6
python tester.py 6
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
