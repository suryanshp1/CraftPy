---
order: 25
id: print-multiple-lines
title: Print multiple matching lines
difficulty: easy
extension: printing-matches
estimate: 10
concepts:
- stdin streaming
- line-by-line matching
test: test_25_print_multiple_lines.py
hints:
- Split stdin into lines with `sys.stdin.read().splitlines()` and test each line separately.
- Keep a boolean `found` flag and print every matching line in original order.
ref_files:
- app/main.py
---

Piping multi-line output into `grep` is one of the most common command-line workflows.
Each line is evaluated independently and matching lines are printed in order.

## Your task

Read all lines from `stdin`, print every line that matches the pattern (skipping non-matches),
and exit `0` if at least one line matched or `1` otherwise.

## What you need to know

Because each line is matched independently, line-start and line-end anchors (`^` and `$`)
apply to every individual line — not only the first and last lines of stdin.

## Step by step

1. Iterate through `sys.stdin.read().splitlines()`.
2. Match your compiled regex against each line.
3. Print matching lines in order and exit `0 if found else 1`.

## Try it yourself

```bash
printf "err: disk full\nok: health\nerr: timeout\n" | python -m app.main -E '^err:'
# err: disk full
# err: timeout
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Stopping after the first matching line** — keep looping through the rest of stdin.
- **Not stripping `\n` before matching `^` / `$`** — use `.splitlines()`.
