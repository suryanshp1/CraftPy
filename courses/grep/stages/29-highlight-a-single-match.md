---
order: 29
id: highlight-a-single-match
title: Highlight a single match
difficulty: easy
extension: highlighting
estimate: 15
concepts:
- ANSI escape codes
- --color=always
test: test_29_highlight_single.py
hints:
- Wrap each matched substring with `\x1b[01;31m` before and `\x1b[m` after (GNU grep's default bold red
  SGR sequence).
- Support `--color=always` in your CLI parser.
ref_files:
- app/main.py
---

Highlighting makes matches jump off the screen in a terminal. GNU `grep` wraps each matched
substring in ANSI **Select Graphic Rendition (SGR)** escape sequences:

- Start (bold red): `\x1b[01;31m`
- Reset: `\x1b[m`

## Your task

Support `--color=always` so a single match on a line is wrapped in `\x1b[01;31m...\x1b[m`:

```text
the \x1b[01;31mcat\x1b[m naps\n
```

## What you need to know

ANSI escape codes are ordinary bytes written to `stdout`. Terminals interpret `\x1b[01;31m`
as "switch text to bold red" and `\x1b[m` as "reset to default styling".

Using the exact sequence `\x1b[01;31m` and `\x1b[m` matches GNU grep's default `GREP_COLORS`
behavior.

## Step by step

1. Parse `--color=always` (and plan for `never` and `auto`).
2. When highlighting is enabled, slice `line` around `(start, end)` and wrap
   `line[start:end]` with `\x1b[01;31m` and `\x1b[m`.

## Try it yourself

```bash
echo "the cat naps" | python -m app.main --color=always -E "cat"
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `\x1b[0m` or `\x1b[31m` instead of `\x1b[01;31m` / `\x1b[m`** — use the exact GNU
  grep escape codes.
- **Forgetting to parse `--color=VALUE`** — split on `"="`: `arg.split("=", 1)[1]`.
