---
order: 3
id: implement-a-repl
title: Implement a REPL
difficulty: easy
extension: base
estimate: 15
concepts:
  - REPL
  - loops
  - EOF
test: test_03_implement_a_repl.py
hints:
  - Remember to flush `$ ` on every iteration of the loop.
  - "Catch `EOFError` (or check `if not line: break`) so your shell closes cleanly."
  - |-
    ```python
    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()
        line = sys.stdin.readline()
        if not line:
            break
        cmd = line.strip()
        if cmd:
            print(f"{cmd.split()[0]}: command not found")
    ```
ref_files:
  - app/main.py
check:
  question: What should a shell do when `input()` / `sys.stdin.readline()` returns EOF (empty string)?
  options:
    - Print `$ ` forever in a busy loop
    - Exit cleanly with status 0
    - Print `command not found`
  answer: 1
  explanation: EOF (Ctrl+D or end of piped script) signals no more input; exiting avoids infinite prompt loops.
---

A real shell does not quit after a single command. It runs a **REPL** — Read, Eval, Print, Loop.

## Your task

Wrap your prompt, read, and command handling in a loop so the user can run multiple commands in a row. Exit cleanly on EOF.

## What you need to know

When the user presses `Ctrl+D` (or input closes), `sys.stdin.readline()` returns `""` (empty string) and `input()` raises `EOFError`. Handling EOF prevents a traceback when input ends.


## The REPL loop

```text
  ┌──► Print "$ " + flush() ──► Read line ──► EOF? ──► Exit 0
  │                                 │
  └────────── Dispatch cmd ◄────────┘
```

## Step by step

1. Put the prompt/read/execute logic inside `while True:`.
2. If `readline()` returns `""` (or `EOFError` is raised), break out of the loop.
3. After executing each command, print `$ ` again at the top of the loop.

## Try it yourself

```bash
python -m app.main
$ cmd1
$ cmd2
```

## Run the tests

```bash
python tester.py 3
```

## Common mistakes

- **Forgetting to flush stdout** — interactive prompts (`$ `) without a trailing newline buffer under pipes unless you call `sys.stdout.flush()`.
- **Printing trailing debug noise to stdout** — tests match stdout lines strictly; write diagnostics to `sys.stderr`.
- **Missing exit or unknown-command handling** — return `<cmd>: command not found` cleanly without crashing the REPL loop.
