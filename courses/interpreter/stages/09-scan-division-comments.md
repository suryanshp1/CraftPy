---
order: 9
id: scan-division-comments
title: "Scanning: Division operator & comments"
difficulty: medium
extension: base
estimate: 15
concepts:
  - comments
  - SLASH
  - peek
test: test_09_scan_division_comments.py
hints:
  - Stopping *before* `\n` lets your main loop handle the newline and increment `line` consistently.
  - Comments produce zero tokens and are completely discarded.
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: When the scanner sees `//`, when should it stop consuming characters?
  options:
    - At the next `/`
    - Right before `\n` (or EOF), keeping line counting accurate
    - After 80 characters
  answer: 1
  explanation: Leaving `\n` for the normal newline branch ensures the line counter increments in
    exactly one place.
---

Emit `SLASH` for `/` and skip everything from `//` until the end of the line.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Division operator & comments**.

### What you need to know

This stage focuses on **comments**, **SLASH**, **peek**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `division and comments`.

## Step by step

1. When you see `/`, check `match('/')`.
2. If true, advance until `peek() == '\n'` or end of input (do NOT consume the newline itself).
3. Otherwise, emit `SLASH / null`.

## Example

Input (`example.lox`):

```lox
()// Comment
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
LEFT_PAREN ( null
RIGHT_PAREN ) null
EOF  null
```

## Run the tests

```bash
python tester.py --only 9
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 9
python tester.py 9
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
