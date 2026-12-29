---
order: 60
id: limiting-history-entries
title: Limiting history entries
difficulty: medium
extension: history
estimate: 15
concepts:
  - history
  - slicing
test: test_60_limiting_history_entries.py
hints:
  - Slice AFTER `enumerate(..., start=1)`, not before!
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_60_limiting_history_entries.py`.
ref_files:
  - app/main.py
---

After hundreds of commands, users usually only want to see the last few entries.

## Your task

Support `history <n>` to print only the last `n` entries while preserving their original 1-based line numbers.

## What you need to know

Enumerate all entries FIRST (`list(enumerate(self.history, start=1))`) and slice `entries[-limit:]` afterward so the original line numbers remain intact.

## Step by step

1. If an integer argument `n` is passed, slice `entries = entries[-n:]` (or `[]` if `n == 0`).
2. Print the sliced entries with their original numbers.

## Try it yourself

```bash
python -m app.main
$ echo 1
$ echo 2
$ echo 3
$ history 2
```

## Run the tests

```bash
python tester.py 60
```

## Common mistakes

- **Off-by-one numbering in `history` output** — history indexes start at `1` and count older entries accurately even when limited with `history N`.
- **Recording empty lines or breaking arrow-key redraws** — clear the current line cleanly (`\r\x1b[K`) and reprint `$ <entry>` on Up/Down navigation.
- **Ignoring `!!` or `!N` expansion failures** — print an explicit error when the referenced history index is out of range instead of crashing.
