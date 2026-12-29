---
order: 58
id: the-history-builtin
title: The history builtin
difficulty: easy
extension: history
estimate: 10
concepts:
  - history
  - builtins
test: test_58_the_history_builtin.py
hints:
  - Record the command BEFORE executing it so `history` lists itself as the last entry.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_58_the_history_builtin.py`.
ref_files:
  - app/main.py
---

Shells remember the commands you run so you can inspect, search, replay, and save them. Start by registering the `history` builtin.

## Your task

Add `history` to `BUILTINS` and initialize an empty `self.history: list[str]` list.

## What you need to know

Each command line entered in the REPL (skipping blank lines) is appended to `self.history` before execution — so `history` itself shows up at the bottom of its own listing.

## Step by step

1. Add `"history"` to `BUILTINS`.
2. Initialize `self.history = []`.
3. Append every non-empty command line to `self.history`.

## Try it yourself

```bash
python -m app.main
$ type history
```

## Run the tests

```bash
python tester.py 58
```

## Common mistakes

- **Off-by-one numbering in `history` output** — history indexes start at `1` and count older entries accurately even when limited with `history N`.
- **Recording empty lines or breaking arrow-key redraws** — clear the current line cleanly (`\r\x1b[K`) and reprint `$ <entry>` on Up/Down navigation.
- **Ignoring `!!` or `!N` expansion failures** — print an explicit error when the referenced history index is out of range instead of crashing.
