---
order: 1
id: execute-a-program
title: Execute a program
difficulty: very_easy
extension: base
estimate: 15
concepts:
- processes
- argv
- subprocess
test: test_01_execute_program.py
hints:
- Parse `sys.argv[1:]` directly instead of `argparse` so flags like `-c` or `--flag` meant for the child
  command are never swallowed.
- Pass the command and its arguments as a **list** (`subprocess.run([command, *cmd_args])`) — never `shell=True`.
- "Minimal implementation:\n```python\nimport subprocess, sys\n\ndef main():\n    args = sys.argv[1:]\n\
  \    if len(args) < 3 or args[0] != \"run\":\n        sys.exit(\"Usage: python -m app.main run <image>\
  \ <command> [args...]\")\n    _image, command, *cmd_args = args[1:]\n    subprocess.run([command, *cmd_args])\n\
  ```"
ref_files:
- app/main.py
check:
  question: Which Linux mechanism gives a container its own isolated PID tree, mount table, and hostname?
  options:
  - Cron jobs
  - Kernel namespaces
  - Virtual environment (`venv`)
  answer: 1
  explanation: Linux namespaces isolate visibility of resources (PID, MNT, NET, UTS, IPC, USER); cgroups
    limit how much of them a container can consume.
---

At the very bottom of `docker run <image> <command> [args...]`, Docker simply executes a
program with a list of arguments. Before adding filesystem isolation, PID namespaces, or
registry pulls, you need to wire up that basic CLI and spawn the requested command safely.

## Your task

Make `python -m app.main run <image> <command> [args...]` run `<command>` with all trailing
`[args...]` preserved verbatim (including spaces and flags like `--flag` or `-c`).

- If the subcommand is not `run`, exit with a non-zero status.
- If `<image>` or `<command>` is missing, exit with a non-zero status.
- For this stage, `<image>` is a placeholder such as `local/test` — ignore it for now.

## What you need to know

Every operating system starts a new program with an **argument vector** (`argv`), a list of
strings where `argv[0]` is the program name and `argv[1:]` are its arguments.

Passing `shell=True` to `subprocess.run()` breaks arguments that contain spaces, quotes, or
shell metacharacters — and opens a command-injection vulnerability. Always pass an explicit
list: `subprocess.run([command, *cmd_args])`.

Using `argparse` directly can also backfire here because `argparse` tries to interpret flags
like `-c` or `-h` that actually belong to the child command. Slicing `sys.argv[1:]` manually
keeps child flags completely untouched.

## Step by step

1. Open `app/main.py`.
2. Read `args = sys.argv[1:]`. Check that `args` starts with `"run"` and has at least 3 items
   (`"run"`, `<image>`, `<command>`).
3. Extract `image = args[1]`, `command = args[2]`, and `cmd_args = args[3:]`.
4. Call `subprocess.run([command, *cmd_args])`.

## Try it yourself

```bash
python -m app.main run ubuntu:latest python3 -c "import sys; print(sys.argv[1:])" "hello world" --flag
```

You should see `['hello world', '--flag']`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `shell=True`** — breaks arguments with spaces (like `"hello world"`) and introduces
  shell-injection bugs.
- **Letting `argparse` swallow child flags** — `run local/test python3 -c "print(1)"` fails if
  your parser treats `-c` as a flag for *your* CLI.
- **Forgetting to fail on bad subcommands** — returning normally exits with code `0` even when
  given `bogus` instead of `run`.
