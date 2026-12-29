---
order: 6
id: implement-type
title: Implement type
difficulty: easy
extension: base
estimate: 15
concepts:
  - type
  - introspection
  - builtins
test: test_06_implement_type.py
hints:
  - Loop over `args` so `type echo` works even if multiple names are passed.
  - Check `BUILTINS` before searching `PATH` (next stage).
  - |-
    ```python
    elif cmd == "type":
        for name in args:
            if name in BUILTINS:
                print(f"{name} is a shell builtin")
            else:
                print(f"{name}: not found")
    ```
ref_files:
  - app/main.py
check:
  question: If both a shell builtin and an executable on `PATH` share a name (like `echo`), which one
    wins in `type`?
  options:
    - The `PATH` executable
    - The shell builtin
    - Whichever is alphabetically first
  answer: 1
  explanation: Shells check builtins first so core state-changing commands (`cd`, `exit`) cannot be
    shadowed or forked unnecessarily.
---

Users need a way to ask the shell what a command resolves to. The `type` builtin reports whether a command is a shell builtin or unknown (and in the next stage, where it lives on disk).

## Your task

Implement the `type` builtin. For each builtin (`exit`, `echo`, `type`), print `<name> is a shell builtin`. For unknown commands, print `<name>: not found`.

## What you need to know

Keep a single constant set or tuple `BUILTINS = {"exit", "echo", "type"}` (and add each new builtin to it as you go). Both `type` and tab completion will reuse this list.

## Step by step

1. Define `BUILTINS = {"exit", "echo", "type"}`.
2. Handle `elif cmd == "type":`.
3. If `target in BUILTINS`, print `f"{target} is a shell builtin"`; otherwise print `f"{target}: not found"`.

## Try it yourself

```bash
python -m app.main
$ type echo
$ type invalid_cmd
```

## Run the tests

```bash
python tester.py 6
```

## Common mistakes

- **Forgetting to flush stdout** — interactive prompts (`$ `) without a trailing newline buffer under pipes unless you call `sys.stdout.flush()`.
- **Printing trailing debug noise to stdout** — tests match stdout lines strictly; write diagnostics to `sys.stderr`.
- **Missing exit or unknown-command handling** — return `<cmd>: command not found` cleanly without crashing the REPL loop.
