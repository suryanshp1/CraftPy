---
order: 5
id: implement-echo
title: Implement echo
difficulty: easy
extension: base
estimate: 10
concepts:
  - builtins
  - echo
  - arguments
test: test_05_implement_echo.py
hints:
  - '`" ".join(args)` automatically collapses multiple spaces once the line is tokenized into
    arguments.'
  - With no arguments, `" ".join([])` is `""`, so `print("")` outputs a blank line.
  - |-
    ```python
    elif cmd == "echo":
        print(" ".join(args))
    ```
ref_files:
  - app/main.py
check:
  question: If a user runs `echo hello    world` (unquoted), why does POSIX `echo` output `hello world`?
  options:
    - Unquoted whitespace splits arguments before `echo` receives them, and `echo` joins argv with
      single spaces
    - "`echo` compresses repeated letters"
    - Terminals collapse multiple spaces
  answer: 0
  explanation: Argument splitting happens in the shell parser before command dispatch; quotes preserve
    inner spaces.
---

`echo` prints its arguments back to the terminal separated by a single space. It is a great way to inspect arguments and test quoting later.

## Your task

Implement the `echo` builtin so `echo arg1 arg2 ...` prints `arg1 arg2 ...` followed by a newline.

## What you need to know

In POSIX shells, `echo` joins its arguments with a single ASCII space (`" "`) and writes a trailing newline (`"\n"`). When given no arguments, it prints just a blank line.

## Step by step

1. Add an `elif cmd == "echo":` branch in your command dispatcher.
2. Print `" ".join(args)`.

## Try it yourself

```bash
python -m app.main
$ echo hello world
```

## Run the tests

```bash
python tester.py 5
```

## Common mistakes

- **Forgetting to flush stdout** — interactive prompts (`$ `) without a trailing newline buffer under pipes unless you call `sys.stdout.flush()`.
- **Printing trailing debug noise to stdout** — tests match stdout lines strictly; write diagnostics to `sys.stderr`.
- **Missing exit or unknown-command handling** — return `<cmd>: command not found` cleanly without crashing the REPL loop.
