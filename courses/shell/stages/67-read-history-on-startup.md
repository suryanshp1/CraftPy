---
order: 67
id: read-history-on-startup
title: Read history on startup
difficulty: easy
extension: history-persistence
estimate: 10
concepts:
  - HISTFILE
  - startup
test: test_67_read_history_on_startup.py
hints:
  - Guard against missing files and `OSError` — starting with a non-existent `HISTFILE` should work
    smoothly.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_67_read_history_on_startup.py`.
ref_files:
  - app/main.py
---

Real shells automatically load your previous session's history when they start, using the `HISTFILE` environment variable.

## Your task

If `HISTFILE` is set and points to an existing file on startup, load its entries into `self.history` and mark them as already persisted.

## What you need to know

Reading `HISTFILE` in `Shell.__init__()` and setting `self.history_appended = len(self.history)` means commands from the file appear in `history` immediately and won't be duplicated when exiting.

## Step by step

1. Check `self.histfile = os.environ.get("HISTFILE") or None` in `__init__`.
2. If it exists as a file, call `_read_history_file(self.histfile)` and set `self.history_appended = len(self.history)`.

## Try it yourself

```bash
HISTFILE=/tmp/myhist python -m app.main
$ history
```

## Run the tests

```bash
python tester.py 67
```

## Common mistakes

- **Re-appending already persisted lines on `history -a`** — track the last written offset so repeated `-a` calls append only *new* commands.
- **Crashing when `HISTFILE` is unset or missing** — guard missing files on startup (`history -r`) and skip persistence gracefully when `HISTFILE` is empty.
- **Forgetting to flush or strip trailing newlines consistently** — write one command per line with `\n` so reloads do not introduce blank entries.
