---
order: 4
id: implement-exit
title: Implement exit
difficulty: easy
extension: base
estimate: 15
concepts:
  - builtins
  - exit-code
  - sys.exit
test: test_04_implement_exit.py
hints:
  - Split the input into `cmd, *args`.
  - Handle `exit` with no arguments (default `0`) as well as `exit 0` or `exit 1`.
  - |-
    ```python
    if cmd == "exit":
        code = int(args[0]) if args else 0
        sys.exit(code)
    ```
ref_files:
  - app/main.py
check:
  question: Why must `cd` be implemented as a shell builtin instead of spawning an external binary?
  options:
    - External binaries cannot read directory names
    - A child process changing its own working directory cannot mutate the parent shell's cwd
    - POSIX forbids `/bin/cd` from existing
  answer: 1
  explanation: Working directory is per-process state; calling `os.chdir()` must happen inside the
    shell process itself.
---

The first **builtin** command every shell needs is `exit`. Unlike external programs, `exit` must run inside the shell process itself so it can terminate the loop.

## Your task

Implement the `exit` builtin. `exit` should quit with status code `0`, and `exit <code>` should quit with the given integer status code.

## What you need to know

A **builtin** is handled directly by your shell code rather than launching a separate program. Calling `sys.exit(code)` terminates the process and hands `code` back to the operating system or parent process.

## Step by step

1. Check if the command name is `"exit"`.
2. If an argument is provided, parse it with `int(args[0])`; otherwise default to `0`.
3. Call `sys.exit(code)`.

## Try it yourself

```bash
python -m app.main
$ exit 0
echo $?
```

## Run the tests

```bash
python tester.py 4
```

## Common mistakes

- **Forgetting to flush stdout** — interactive prompts (`$ `) without a trailing newline buffer under pipes unless you call `sys.stdout.flush()`.
- **Printing trailing debug noise to stdout** — tests match stdout lines strictly; write diagnostics to `sys.stderr`.
- **Missing exit or unknown-command handling** — return `<cmd>: command not found` cleanly without crashing the REPL loop.
