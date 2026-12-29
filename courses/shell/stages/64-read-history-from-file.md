---
order: 64
id: read-history-from-file
title: Read history from file
difficulty: medium
extension: history-persistence
estimate: 15
concepts:
  - history
  - file-io
test: test_64_read_history_from_file.py
hints:
  - Skip empty lines so blank entries do not pollute history numbering.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_64_read_history_from_file.py`.
ref_files:
  - app/main.py
---

History becomes truly useful when it survives across sessions. Start with `history -r <path>` to read saved commands into memory.

## Your task

Implement `history -r <path>`: read non-empty lines from `<path>` and append them to `self.history`.

## What you need to know

Strip trailing `\r\n` from each line and skip blank lines. Update `self.history_appended = len(self.history)` so entries loaded from disk are not treated as unsaved when appending later.

## Step by step

1. In `_builtin_history()`, handle `len(args) >= 2 and args[0] == "-r"`.
2. Read non-empty lines and append to `self.history`.
3. Handle missing files with `OSError` message to stderr.

## Try it yourself

```bash
python -m app.main
$ history -r saved.txt
$ history
```

## Run the tests

```bash
python tester.py 64
```

## Common mistakes

- **Re-appending already persisted lines on `history -a`** — track the last written offset so repeated `-a` calls append only *new* commands.
- **Crashing when `HISTFILE` is unset or missing** — guard missing files on startup (`history -r`) and skip persistence gracefully when `HISTFILE` is empty.
- **Forgetting to flush or strip trailing newlines consistently** — write one command per line with `\n` so reloads do not introduce blank entries.
