---
order: 1
id: match-a-literal-character
title: Match a literal character
difficulty: very_easy
extension: base
estimate: 10
concepts:
- exit codes
- stdin
- substring search
test: test_01_literal.py
hints:
- When `pattern` is a single character, Python's `in` operator checks whether it appears anywhere in `input_line`.
- 'Return exit code `0` on a match and `1` when nothing matches: `sys.exit(0 if match_pattern(input_line,
  pattern) else 1)`.'
- Always send debug logs to `sys.stderr` so later stages that inspect `stdout` stay clean.
ref_files:
- app/main.py
check:
  question: What exit code does `grep` return when NO match is found?
  options:
  - '0'
  - '1'
  - '2'
  answer: 1
  explanation: grep exits `0` on match, `1` on no match, and `2` on errors (like invalid regex syntax
    or missing files).
---

Every regex engine starts with the simplest possible rule: does a single character appear
inside the input text? In this stage you wire up the CLI contract and match a single literal
character.

## Your task

Make `python -m app.main -E <pattern>` read from stdin, check if the single-character
`pattern` occurs anywhere in the input, and exit with code:

- `0` if it matches,
- `1` if it does not match.

Do **not** import Python's `re` module anywhere in this course — the entire goal is to build
the engine yourself.

## What you need to know

Unix tools like `grep` communicate their result in two ways:

1. **Exit code** — `0` means "found at least one match", `1` means "no match", and `2` means
   an error (such as invalid flags or a broken pattern).
2. **Standard output** — matching lines (we start testing stdout explicitly in the Printing
   Matches extension).

Because `stdout` is reserved for actual matches, send any debug messages to `sys.stderr`.

## Step by step

1. Open `app/main.py` and inspect `match_pattern()` and `main()`.
2. In `main()`, uncomment the call to `match_pattern(input_line, pattern)` and exit with `0`
   or `1`.
3. Verify that `len(pattern) == 1` returns `pattern in input_line`.

## Try it yourself

```bash
echo -n "dog" | python -m app.main -E "d"
echo $?   # 0

echo -n "dog" | python -m app.main -E "f"
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Printing debug logs to `stdout`** — use `print(..., file=sys.stderr)`.
- **Using `import re`** — build the matcher from plain Python logic.
- **Returning `0` when nothing matches** — remember `0` is match, `1` is no match.
