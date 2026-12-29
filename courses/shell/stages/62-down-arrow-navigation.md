---
order: 62
id: down-arrow-navigation
title: Down-arrow navigation
difficulty: medium
extension: history
estimate: 15
concepts:
  - history
  - termios
  - escape-sequences
test: test_62_down_arrow_navigation.py
hints:
  - If `hist_index is None`, Down arrow does nothing.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_62_down_arrow_navigation.py`.
ref_files:
  - app/main.py
---

The **Down arrow** key sends `\x1b[B`. It walks back forward through history and restores whatever you were originally typing.

## Your task

When the user presses Down arrow (`\x1b[B`) while browsing history, advance toward newer entries and restore `saved_line` when moving past the newest entry.

## What you need to know

If `hist_index < len(self.history) - 1`, increment `hist_index` and display that entry. Otherwise reset `hist_index = None` and call `replace_line(saved_line)`.

## Step by step

1. In the `\x1b[` handler, handle `code == b"B"`.
2. Increment `hist_index` or restore `saved_line` when past the end.

## Try it yourself

```bash
python -m app.main
$ echo a
$ echo b
$ <UP><UP><DOWN><ENTER>
```

## Run the tests

```bash
python tester.py 62
```

## Common mistakes

- **Off-by-one numbering in `history` output** — history indexes start at `1` and count older entries accurately even when limited with `history N`.
- **Recording empty lines or breaking arrow-key redraws** — clear the current line cleanly (`\r\x1b[K`) and reprint `$ <entry>` on Up/Down navigation.
- **Ignoring `!!` or `!N` expansion failures** — print an explicit error when the referenced history index is out of range instead of crashing.
