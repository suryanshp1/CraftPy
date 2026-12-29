---
order: 5
id: scan-lexical-errors
title: "Scanning: Lexical errors"
difficulty: medium
extension: base
estimate: 15
concepts:
  - error recovery
  - stderr
  - exit code 65
test: test_05_scan_lexical_errors.py
hints:
  - Use `print(..., file=sys.stderr)` so errors do not mix into `stdout`.
  - Exit code 65 comes from BSD `sysexits.h` (`EX_DATAERR`) and is the standard Lox compile/lexical
    error code.
ref_files:
  - app/scanner.py
  - app/tokens.py
  - app/main.py
check:
  question: When the scanner encounters an unexpected character like `@`, why keep scanning the rest
    of the file?
  options:
    - So the user sees all lexical errors in one run instead of fixing one typo per invocation
    - Because `@` is always ignored as a comment
    - Exit code 65 requires EOF to be printed first
  answer: 0
  explanation: Reporting all errors while still returning exit code 65 gives far better developer
    feedback than crashing on the first error.
---

Report unexpected characters to `stderr`, continue scanning the rest of the file, and exit with status code **65**.

## Your task

Extend your **lexical scanning (`app/scanner.py`)** so `python -m app.main tokenize <file.lox>` passes **Scanning: Lexical errors**.

### What you need to know

This stage focuses on **error recovery**, **stderr**, **exit code 65**. Keep stdout reserved strictly for Lox output/tokens/AST strings and write any syntax (`65`) or runtime (`70`) errors to `stderr`.

Test scenarios verified here: `lexical errors`.

## Step by step

1. On any unrecognized character `c`, write `[line {line}] Error: Unexpected character: {c}` to `stderr`.
2. Set a `had_error = True` flag and keep scanning valid tokens.
3. Still print all valid tokens and `EOF  null` to `stdout`, then call `sys.exit(65)` if `had_error` is true.

## Example

Input (`example.lox`):

```lox
,.$(#
```

Command:

```bash
python -m app.main tokenize example.lox
```

Expected output:

```text
COMMA , null
DOT . null
LEFT_PAREN ( null
EOF  null
```

## Run the tests

```bash
python tester.py --only 5
```

## Try it yourself

Save a small `.lox` snippet to `example.lox`, then run:

```bash
python -m app.main tokenize example.lox
```

Verify this stage in isolation (and with regressions):

```bash
python tester.py --only 5
python tester.py 5
```

## Common mistakes

- **Missing the two spaces on `EOF`** — tokens format as `<TYPE> <LEXEME> <LITERAL>`; because `EOF` has an empty lexeme, it prints `EOF  null`.
- **Wrong exit code on lexical errors** — write errors to `stderr` (`[line N] Error: ...`), continue scanning the rest of the file, and exit with status **`65`**.
- **Not advancing past multi-character tokens** — check `=` lookahead for `==`, `!=`, `<=`, `>=`, and `//` comments carefully so characters aren't emitted twice.
