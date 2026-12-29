---
order: 28
id: process-multiple-input-lines
title: Process multiple input lines
difficulty: medium
extension: multiple-matches
estimate: 10
concepts:
- multi-line scanning
- -o
test: test_28_only_matching_multiline.py
hints:
- Call `find_all_matches(ast, line)` on every line of stdin (or every line of each file).
- Lines with no matches produce no output; anchors like `^` still evaluate per line.
ref_files:
- app/main.py
---

Combine `-o` with multi-line input so every match from every line is printed in order, one
per line.

## Your task

Process all input lines with `-o`, emitting every non-overlapping match across every line
and exiting `0` if at least one match was found (else `1`).

## What you need to know

If `process_lines()` calls `find_all_matches(ast, line)` for each line, multi-line `-o` works
cleanly with anchors (`^foo`), files, `-r`, and `--color` alike!

## Step by step

1. Confirm `process_lines()` loops over every line and prints every span in `spans`.
2. Confirm lines with zero matches are silently skipped.

## Try it yourself

```bash
printf "id=10 ok=20\nno numbers\nid=30\n" | python -m app.main -o -E '\d+'
# 10
# 20
# 30
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Stopping after the first line that matches** — keep scanning all remaining lines.
