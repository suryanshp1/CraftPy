---
order: 68
id: write-history-on-exit
title: Write history on exit
difficulty: easy
extension: history-persistence
estimate: 10
concepts:
  - HISTFILE
  - exit
test: test_68_write_history_on_exit.py
hints:
  - Do not call `_save_histfile_on_exit()` if `exit` is running inside a pipeline sub-stage.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_68_write_history_on_exit.py`.
ref_files:
  - app/main.py
---

Now save history automatically when the user exits the shell so nothing is lost between sessions.

## Your task

When `HISTFILE` is set, save history to `HISTFILE` on `exit` (and on EOF / `Ctrl+D`).

## What you need to know

Calling `_save_histfile_on_exit()` before `sys.exit()` (and when `read_line()` returns `None` on EOF) ensures history persists cleanly whether the user runs `exit` or presses `Ctrl+D`.

## Step by step

1. Call `self._save_histfile_on_exit()` in both the `exit` builtin and the EOF branch of `run()`.
2. Create the file if it does not exist yet.

## Try it yourself

```bash
HISTFILE=/tmp/myhist python -m app.main
$ echo remember_me
$ exit
cat /tmp/myhist
```

## Run the tests

```bash
python tester.py 68
```

## Common mistakes

- **Re-appending already persisted lines on `history -a`** — track the last written offset so repeated `-a` calls append only *new* commands.
- **Crashing when `HISTFILE` is unset or missing** — guard missing files on startup (`history -r`) and skip persistence gracefully when `HISTFILE` is empty.
- **Forgetting to flush or strip trailing newlines consistently** — write one command per line with `\n` so reloads do not introduce blank entries.
