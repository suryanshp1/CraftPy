---
order: 63
id: executing-commands-from-history
title: Executing commands from history
difficulty: medium
extension: history
estimate: 20
concepts:
  - history
  - expansion
  - replay
test: test_63_executing_commands_from_history.py
hints:
  - Remember history indices are 1-based while Python lists are 0-based (`self.history[idx - 1]`).
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_63_executing_commands_from_history.py`.
ref_files:
  - app/main.py
---

Typing `!n` lets you re-run history entry number `n` straight away without arrow keys.

## Your task

When the user enters `!n` (where `n` is a 1-based positive integer), look up `self.history[n - 1]`, echo the expanded command line, record it in history, and execute it.

## What you need to know

Perform `!n` expansion right before recording the line in `self.history` so the expanded command is what gets stored and executed. If `n` is out of range, print an error to stderr (`sh: !n: event not found`).

## Step by step

1. Match `re.fullmatch(r"!(\d+)", line.strip())`.
2. If `1 <= idx <= len(self.history)`, replace `line = self.history[idx - 1]` and print it.
3. Otherwise print an error and return.

## Try it yourself

```bash
python -m app.main
$ echo replay_me
$ !1
```

## Run the tests

```bash
python tester.py 63
```

## Common mistakes

- **Off-by-one numbering in `history` output** — history indexes start at `1` and count older entries accurately even when limited with `history N`.
- **Recording empty lines or breaking arrow-key redraws** — clear the current line cleanly (`\r\x1b[K`) and reprint `$ <entry>` on Up/Down navigation.
- **Ignoring `!!` or `!N` expansion failures** — print an explicit error when the referenced history index is out of range instead of crashing.
