---
order: 59
id: listing-history
title: Listing history
difficulty: medium
extension: history
estimate: 15
concepts:
  - history
  - formatting
test: test_59_listing_history.py
hints:
  - Make sure `history` writes to its `out` stream so `history | grep echo` and `history > h.txt`
    both work!
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_59_listing_history.py`.
ref_files:
  - app/main.py
---

When run with no arguments, `history` displays every recorded command numbered starting from 1.

## Your task

Print each history entry as `f"{idx:>5}  {entry}"` (1-indexed, right-aligned index, two spaces, command).

## What you need to know

Using `enumerate(self.history, start=1)` matches Bash's exact numbering and formatting convention.

## Step by step

1. Iterate `for idx, entry in enumerate(self.history, start=1):`.
2. Write `f"{idx:>5}  {entry}\n"` to `out`.

## Try it yourself

```bash
python -m app.main
$ echo one
$ echo two
$ history
```

## Run the tests

```bash
python tester.py 59
```

## Common mistakes

- **Off-by-one numbering in `history` output** — history indexes start at `1` and count older entries accurately even when limited with `history N`.
- **Recording empty lines or breaking arrow-key redraws** — clear the current line cleanly (`\r\x1b[K`) and reprint `$ <entry>` on Up/Down navigation.
- **Ignoring `!!` or `!N` expansion failures** — print an explicit error when the referenced history index is out of range instead of crashing.
