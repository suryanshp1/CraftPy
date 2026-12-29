---
order: 24
id: print-a-single-matching-line
title: Print a single matching line
difficulty: easy
extension: printing-matches
estimate: 10
concepts:
- stdout
- line filtering
test: test_24_print_single_line.py
hints:
- When reading from `stdin`, write matching lines to `sys.stdout` followed by `\n` — the same way you
  do for files.
- When nothing matches, print nothing to `stdout` and exit `1`.
ref_files:
- app/main.py
---

In the base stages, your program only communicated via exit code (`0` or `1`). Real `grep`
prints every matching line to `stdout` even when reading from `stdin`.

## Your task

When a single line on `stdin` matches the pattern, print that full line (ending with `\n`)
to `stdout` and exit `0`. When it does not match, print nothing and exit `1`.

## What you need to know

Unifying `stdin` and file search behind one `process_lines()` helper guarantees identical
output and exit-code behavior across both paths.

## Step by step

1. When a line matches, write `f"{line}\n"` to `sys.stdout`.
2. Ensure no debug messages are printed to `stdout` (keep them on `sys.stderr`).
3. Exit `0` on match, `1` on no match.

## Try it yourself

```bash
echo "my cat naps" | python -m app.main -E "cat"
# my cat naps

echo "my cat naps" | python -m app.main -E "dog"
# (empty output, exit code 1)
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Printing only the matched substring instead of the full line** — substring-only output
  belongs to `-o` (stages 26–28).
- **Double newlines** — `splitlines()` strips `\n`, so write `f"{line}\n"` once.
