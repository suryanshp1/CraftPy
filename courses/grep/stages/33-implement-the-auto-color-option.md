---
order: 33
id: implement-the-auto-color-option
title: Implement the auto color option
difficulty: medium
extension: highlighting
estimate: 20
concepts:
- TTY detection
- isatty
- PTY
- --color=auto
test: test_33_color_auto.py
hints:
- Use `sys.stdout.isatty()` when `--color=auto` is passed.
- It returns `True` in a real terminal (PTY) and `False` when stdout is redirected to a pipe or file.
ref_files:
- app/main.py
---

The smartest mode is `--color=auto`: colorize matches when a human is reading in a terminal,
and emit clean plain text when output is piped into another program or saved to a file.

## Your task

Support `--color=auto`:

- When `sys.stdout.isatty()` is `True` (terminal / PTY): wrap matches with
  `\x1b[01;31m...\x1b[m`.
- When `sys.stdout.isatty()` is `False` (pipe / redirect): print plain text with no escape
  codes.

## What you need to know

```python
def use_color_output(color_mode: str) -> bool:
    if color_mode == "always":
        return True
    if color_mode == "auto":
        return sys.stdout.isatty()
    return False
```

The test harness verifies both sides for real:

1. Piped mode via `subprocess.run(..., capture_output=True)` -> expects plain text.
2. Terminal mode via a real OS PTY (`pty.openpty()`) -> expects `\x1b[01;31m...\x1b[m`.

## Step by step

1. Accept `--color=auto` in your CLI argument parser.
2. Implement `use_color_output()` returning `sys.stdout.isatty()` for `"auto"`.
3. Run the full suite — you built a real regex engine and grep CLI from scratch!

## Try it yourself

```bash
# In your terminal (TTY): highlighted in red!
python -m app.main --color=auto -E "cat" sample.txt

# Piped to cat (not a TTY): plain text!
python -m app.main --color=auto -E "cat" sample.txt | cat
```

## Run the tests

```bash
python tester.py --all
```

## Common mistakes

- **Checking `sys.stdin.isatty()` instead of `sys.stdout.isatty()`** — color depends on where
  output goes, not where input came from.
- **Forgetting to test in a pipe** — `grep --color=auto ... | cat` must have zero escape codes.
