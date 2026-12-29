---
order: 11
id: scan-multiline-errors
title: "Scanning: Multi-line errors"
difficulty: medium
extension: base
estimate: 10
concepts:
  - line tracking
  - error reporting
test: test_11_scan_multiline_errors.py
hints:
  - Check that `// comment\n@` reports line **2**, not line 1.
  - Inspect `tests/test_11_scan_multiline_errors.py` and run `python -m app.main tokenize
    example.lox` on the smallest failing case to compare stdout, stderr, and exit code (`0`, `65`,
    or `70`).
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: If an error occurs on line 3 after two blank lines, what line number must stderr report?
  options:
    - Line 1
    - Line 3
    - Byte offset 3
  answer: 1
  explanation: Skipping blank lines must still increment `line` on every `\n` so diagnostics point to
    the true source line.
---

Ensure lexical errors across multiple lines report the exact line number where each bad character occurred.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Multi-line errors**.

### What you need to know

This stage focuses on **line tracking**, **error reporting**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `multiline errors`.

## Step by step

1. Verify `self.line` starts at 1 and increments on every `\n`, including after comments.
2. Ensure each error prints `[line N] Error: Unexpected character: <ch>` to `stderr`.

## Example

Input (`example.lox`):

```lox
# (
) @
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
python tester.py --only 11
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 11
python tester.py 11
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
