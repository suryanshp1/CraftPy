---
order: 31
id: highlight-matches-in-multiple-lines
title: Highlight matches in multiple lines
difficulty: easy
extension: highlighting
estimate: 10
concepts:
- multi-line highlighting
- ANSI escape codes
test: test_31_highlight_multiline.py
hints:
- Call `highlight_line(line, spans)` independently for each matching line.
- Non-matching lines are still omitted.
ref_files:
- app/main.py
---

Every matching line in multi-line input should have all of its matches highlighted, while
non-matching lines are skipped as usual.

## Your task

Highlight every match across multiple lines with `--color=always`:

```text
first 10
no digits
second 20 and 30
```

Outputs:

```text
first \x1b[01;31m10\x1b[m
second \x1b[01;31m20\x1b[m and \x1b[01;31m30\x1b[m
```

## Step by step

1. Confirm `process_lines()` calls `highlight_line(line, spans)` for each line when
   `color_enabled` is `True`.
2. Ensure non-matching lines are skipped and exit code reflects whether any line matched.

## Try it yourself

```bash
printf "first 10\nno digits\nsecond 20 and 30\n" | python -m app.main --color=always -E '\d+'
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting to reset (`\x1b[m`) at the end of every match** — colors bleed into the rest
  of the line and subsequent lines.

## Verification checklist

- Contract from `tests/test_31_highlight_multiline.py`: Stage 31 — Highlight matches in multiple lines (--color=always)..
- Scenarios covered: `highlights across multiple lines`.
- Keep earlier stages passing: run `python tester.py 31` after `python tester.py --only 31` turns green.
