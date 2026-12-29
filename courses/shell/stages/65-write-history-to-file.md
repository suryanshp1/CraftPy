---
order: 65
id: write-history-to-file
title: Write history to file
difficulty: medium
extension: history-persistence
estimate: 15
concepts:
  - history
  - file-io
test: test_65_write_history_to_file.py
hints:
  - Include `history -w out.txt` itself since commands are appended to `self.history` before
    execution.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_65_write_history_to_file.py`.
ref_files:
  - app/main.py
---

Complement `-r` with `history -w <path>` to save the current session's commands to disk.

## Your task

Implement `history -w <path>`: write all entries in `self.history` (one per line, trailing newline) to `<path>`, overwriting any previous content.

## What you need to know

Opening in `"w"` mode replaces existing content. Update `self.history_appended = len(self.history)` so a later `-a` will only append newer commands.

## Step by step

1. Handle `history -w <path>` by writing `entry + "\n"` for every entry in `self.history`.
2. Set `self.history_appended = len(self.history)`.

## Try it yourself

```bash
python -m app.main
$ echo save_me
$ history -w out.txt
$ cat out.txt
```

## Run the tests

```bash
python tester.py 65
```

## Common mistakes

- **Re-appending already persisted lines on `history -a`** — track the last written offset so repeated `-a` calls append only *new* commands.
- **Crashing when `HISTFILE` is unset or missing** — guard missing files on startup (`history -r`) and skip persistence gracefully when `HISTFILE` is empty.
- **Forgetting to flush or strip trailing newlines consistently** — write one command per line with `\n` so reloads do not introduce blank entries.
