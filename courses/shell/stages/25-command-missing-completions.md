---
order: 25
id: command-missing-completions
title: Missing completions
difficulty: easy
extension: completions
estimate: 10
concepts:
  - bell
  - tab-completion
test: test_25_missing_completions.py
hints:
  - Use `sys.stdout.write("\x07"); sys.stdout.flush()`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_25_missing_completions.py`.
ref_files:
  - app/main.py
---

When nothing matches what the user typed, the shell should stay polite and signal the miss with the ASCII **bell** character (`\x07`).

## Your task

When `TAB` finds zero matches for the current prefix, write `\x07` to stdout and leave the input buffer unchanged.

## What you need to know

`\x07` (BEL) tells the terminal to beep or flash visually without altering the text on screen.

## Step by step

1. If `matches` is empty on `TAB`, write `"\x07"` and flush stdout.
2. Do not modify `buf`.

## Try it yourself

```bash
python -m app.main
$ xyz_nope<TAB>
```

## Run the tests

```bash
python tester.py 25
```

## Common mistakes

- **Forgetting to flush after writing completion text** — raw terminal output and bell bytes (`\x07`) stall unless flushed immediately.
- **Completing builtins and forgetting `PATH` executables (or vice versa)** — deduplicate matches across builtins and executable files in `PATH`.
- **Crashing on unreadable directories in `PATH`** — skip missing or permission-denied entries when scanning executables.
