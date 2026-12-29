---
order: 66
id: append-history-to-file
title: Append history to file
difficulty: hard
extension: history-persistence
estimate: 25
concepts:
  - history
  - append
  - cursor
test: test_66_append_history_to_file.py
hints:
  - Test calling `history -a` twice in a row — the first command must appear only once!
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_66_append_history_to_file.py`.
ref_files:
  - app/main.py
---

Running `history -a <path>` multiple times in one session should **only append new commands** added since the last write/append — never duplicate old lines.

## Your task

Implement `history -a <path>` to append only history entries added after the previous `-a`, `-w`, `-r`, or startup load.

## What you need to know

Maintain an integer watermark `self.history_appended`. On `-a`, write `self.history[self.history_appended:]` in `"a"` mode and then advance `self.history_appended = len(self.history)`.

## Step by step

1. Slice `new_entries = self.history[self.history_appended:]`.
2. If the target file exists, is non-empty, and does not end with `\n`, write a leading `\n` first.
3. Append each new entry and update `self.history_appended = len(self.history)`.

## Try it yourself

```bash
python -m app.main
$ echo first
$ history -a h.txt
$ echo second
$ history -a h.txt
```

## Run the tests

```bash
python tester.py 66
```

## Common mistakes

- **Re-appending already persisted lines on `history -a`** — track the last written offset so repeated `-a` calls append only *new* commands.
- **Crashing when `HISTFILE` is unset or missing** — guard missing files on startup (`history -r`) and skip persistence gracefully when `HISTFILE` is empty.
- **Forgetting to flush or strip trailing newlines consistently** — write one command per line with `\n` so reloads do not introduce blank entries.
