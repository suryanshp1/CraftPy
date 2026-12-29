---
order: 24
id: completion-with-arguments
title: Completion with arguments
difficulty: medium
extension: completions
estimate: 15
concepts:
  - tab-completion
  - trailing-space
test: test_24_completion_with_arguments.py
hints:
  - Make sure the trailing space is added to `buf` as well as printed, otherwise `echohello` would
    be executed!
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_24_completion_with_arguments.py`.
ref_files:
  - app/main.py
---

A great completion saves you a keystroke: after completing a command name unambiguously, append a trailing space so you can immediately type its arguments.

## Your task

When `TAB` uniquely completes a command (e.g. `ech<TAB>`), add a trailing space (`echo `) so typing `hello<ENTER>` runs `echo hello`.

## What you need to know

Appending `" "` only on a **unique** match means `ech<TAB>hello<ENTER>` executes `echo hello` directly without needing to press space.

## Step by step

1. When there is 1 match, compute `addition = match[len(word):] + " "`.
2. Append `addition` to both your input buffer `buf` and write it to stdout.

## Try it yourself

```bash
python -m app.main
$ ech<TAB>hello<ENTER>
```

## Run the tests

```bash
python tester.py 24
```

## Common mistakes

- **Forgetting to flush after writing completion text** — raw terminal output and bell bytes (`\x07`) stall unless flushed immediately.
- **Completing builtins and forgetting `PATH` executables (or vice versa)** — deduplicate matches across builtins and executable files in `PATH`.
- **Crashing on unreadable directories in `PATH`** — skip missing or permission-denied entries when scanning executables.
