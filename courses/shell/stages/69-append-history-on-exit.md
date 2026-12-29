---
order: 69
id: append-history-on-exit
title: Append history on exit
difficulty: medium
extension: history-persistence
estimate: 15
concepts:
  - HISTFILE
  - append
  - exit
test: test_69_append_history_on_exit.py
hints:
  - Double-check that an existing `HISTFILE` without a trailing newline still puts the first new
    command on its own line.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_69_append_history_on_exit.py`.
ref_files:
  - app/main.py
---

If `HISTFILE` already had commands from an earlier session, exiting should **append** only the new commands from this session instead of duplicating the old ones or wiping concurrent updates.

## Your task

On exit with `HISTFILE` set, append only `self.history[self.history_appended:]` to `HISTFILE`.

## What you need to know

Because startup set `self.history_appended = len(self.history)`, calling `_append_history_file(self.histfile)` on exit naturally creates a new file when missing AND appends only new entries without duplicates when the file already exists!

## Step by step

1. Reuse `_append_history_file(self.histfile)` inside `_save_histfile_on_exit()`.
2. Verify pre-existing lines appear exactly once and new lines are appended at the end.

## Try it yourself

```bash
HISTFILE=/tmp/myhist python -m app.main
$ echo session_two
$ exit
```

## Run the tests

```bash
python tester.py 69
```

## Common mistakes

- **Re-appending already persisted lines on `history -a`** — track the last written offset so repeated `-a` calls append only *new* commands.
- **Crashing when `HISTFILE` is unset or missing** — guard missing files on startup (`history -r`) and skip persistence gracefully when `HISTFILE` is empty.
- **Forgetting to flush or strip trailing newlines consistently** — write one command per line with `\n` so reloads do not introduce blank entries.
