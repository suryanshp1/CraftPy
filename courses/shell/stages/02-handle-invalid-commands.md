---
order: 2
id: handle-invalid-commands
title: Handle invalid commands
difficulty: easy
extension: base
estimate: 15
concepts:
  - stdin
  - command-not-found
  - parsing
test: test_02_handle_invalid_commands.py
hints:
  - Use `cmd = line.strip().split()[0]` after checking the line is non-empty.
  - "The exact message format is `<command>: command not found` followed by a newline."
  - |-
    ```python
    command = input().strip()
    if command:
        print(f"{command.split()[0]}: command not found")
    ```
ref_files:
  - app/main.py
check:
  question: When a user types an unknown command `foo`, what should an interactive shell print?
  options:
    - Crash with exit code 1
    - "`foo: command not found` and return to the `$ ` prompt"
    - Ignore it silently
  answer: 1
  explanation: Interactive shells report errors cleanly and stay alive so the session continues uninterrupted.
---

Once the prompt is visible, the shell needs to read what the user typed and react when the command does not exist.

## Your task

Read one line from stdin. For any unrecognized command `<cmd>`, print `<cmd>: command not found`.

## What you need to know

`input()` (or `sys.stdin.readline()`) blocks until the user presses Enter. Strip the trailing newline and ignore empty input before reporting unknown commands. Split on whitespace to extract the command name — later stages will replace simple splitting with quote-aware parsing.

## Step by step

1. Print `$ ` and flush stdout.
2. Read a command line with `input()` (or `sys.stdin.readline()`).
3. Extract the command name (first word) and print `f"{cmd}: command not found"`.

## Try it yourself

```bash
python -m app.main
$ invalid_command
```

## Run the tests

```bash
python tester.py 2
```

## Common mistakes

- **Forgetting to flush stdout** — interactive prompts (`$ `) without a trailing newline buffer under pipes unless you call `sys.stdout.flush()`.
- **Printing trailing debug noise to stdout** — tests match stdout lines strictly; write diagnostics to `sys.stderr`.
- **Missing exit or unknown-command handling** — return `<cmd>: command not found` cleanly without crashing the REPL loop.
