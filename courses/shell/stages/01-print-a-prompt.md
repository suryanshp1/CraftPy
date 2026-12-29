---
order: 1
id: print-a-prompt
title: Print a prompt
difficulty: very_easy
extension: base
estimate: 10
concepts:
  - stdout
  - flushing
  - prompt
test: test_01_print_a_prompt.py
hints:
  - Use `sys.stdout.write("$ ")` instead of `print("$ ")` so there is no newline.
  - Remember to call `sys.stdout.flush()` immediately after writing.
  - |-
    ```python
    import sys
    sys.stdout.write("$ ")
    sys.stdout.flush()
    ```
ref_files:
  - app/main.py
check:
  question: Why must a shell call `sys.stdout.flush()` after writing `"$ "`?
  options:
    - To clear previous terminal output
    - Because there is no newline, stdout buffering can hold the prompt back from pipes/testers
    - To convert ASCII to UTF-8
  answer: 1
  explanation: When stdout is block-buffered (e.g., under a test harness pipe) or lacks `\n`, text
    sits in the buffer until flushed.
---

Every interactive shell starts by letting the user know it is ready for input. It does that by printing a **prompt**.

## Your task

Write `$ ` (dollar sign followed by a single space, no trailing newline) to standard output and flush it immediately.

## What you need to know

Python buffers stdout when it is not connected to a line-buffered terminal or when there is no trailing newline. Calling `sys.stdout.flush()` (or `print("$ ", end="", flush=True)`) ensures the `$ ` prompt appears right away instead of sitting in a buffer.

## Step by step

1. Open `app/main.py`.
2. Write `$ ` to `sys.stdout` without a newline.
3. Call `sys.stdout.flush()` so the tester sees the prompt immediately.

## Try it yourself

```bash
python -m app.main
```

## Run the tests

```bash
python tester.py 1
```

## Common mistakes

- **Forgetting to flush stdout** — interactive prompts (`$ `) without a trailing newline buffer under pipes unless you call `sys.stdout.flush()`.
- **Printing trailing debug noise to stdout** — tests match stdout lines strictly; write diagnostics to `sys.stderr`.
- **Missing exit or unknown-command handling** — return `<cmd>: command not found` cleanly without crashing the REPL loop.
