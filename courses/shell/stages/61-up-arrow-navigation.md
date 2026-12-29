---
order: 61
id: up-arrow-navigation
title: Up-arrow navigation
difficulty: medium
extension: history
estimate: 25
concepts:
  - history
  - termios
  - escape-sequences
test: test_61_up_arrow_navigation.py
hints:
  - Always clamp `hist_index` at `0` so extra Up presses stay on the oldest entry.
  - Remember to update `buf` as well as stdout so pressing Enter executes the recalled command!
ref_files:
  - app/main.py
---

Pressing the **Up arrow** key sends the 3-byte ANSI escape sequence `\x1b[A`. Your raw-mode line editor can intercept it to recall previous commands.

## Your task

When the user presses Up arrow (`\x1b[A`), replace the current line with the previous command from `self.history`. Pressing Up repeatedly walks backwards and stops at the oldest entry.

## What you need to know

Track `hist_index: Optional[int] = None` during each `read_line()` call. On the first Up press, save the in-progress buffer into `saved_line` and jump to `len(self.history) - 1`. Visually erase the old buffer with `"\b \b" * len(buf)` and write the selected entry.

## Step by step

1. When reading `\x1b`, use `select.select([fd], [], [], 0.05)` to read `[` and `A`.
2. Move `hist_index` backward (clamped at `0`).
3. Replace both `buf` and the terminal display with `self.history[hist_index]`.

## Try it yourself

```bash
python -m app.main
$ echo alpha
$ <UP><ENTER>
```

## Run the tests

```bash
python tester.py 61
```

## Common mistakes

- **Off-by-one numbering in `history` output** — history indexes start at `1` and count older entries accurately even when limited with `history N`.
- **Recording empty lines or breaking arrow-key redraws** — clear the current line cleanly (`\r\x1b[K`) and reprint `$ <entry>` on Up/Down navigation.
- **Ignoring `!!` or `!N` expansion failures** — print an explicit error when the referenced history index is out of range instead of crashing.
