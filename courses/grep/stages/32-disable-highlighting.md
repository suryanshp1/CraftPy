---
order: 32
id: disable-highlighting
title: Disable highlighting
difficulty: easy
extension: highlighting
estimate: 10
concepts:
- CLI options
- --color=never
test: test_32_color_never.py
hints:
- When `--color=never` is passed, never emit ANSI escape codes — even when stdout is a terminal (TTY).
- Default `color_mode` to `'never'` when `--color` is omitted so earlier stages stay plain.
ref_files:
- app/main.py
---

When piping output or writing logs, ANSI escape codes get in the way. `--color=never`
explicitly disables highlighting — even when running interactively in a real terminal.

## Your task

Support `--color=never`: emit plain matching lines with **no** ANSI escape sequences both
when stdout is piped and when stdout is attached to a TTY.

## What you need to know

The test suite runs your program in two modes for this stage:

1. Piped (`subprocess.run` with captured stdout).
2. Attached to a real **pseudo-terminal (PTY)** where `sys.stdout.isatty()` is `True`.

In both cases, `--color=never` must output plain text with no `\x1b[01;31m`.

## Step by step

1. Accept `--color=never` in your CLI parser (and reject invalid values with exit code `2`).
2. Return `False` from `use_color_output("never")`.

## Try it yourself

```bash
python -m app.main --color=never -E "cat" sample.txt
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Still checking `isatty()` when `--color=never` is explicitly given** — explicit `never`
  always wins over TTY detection.
