---
order: 8
id: run-a-program
title: Run a program
difficulty: medium
extension: base
estimate: 25
concepts:
  - subprocess
  - argv[0]
  - exec
test: test_08_run_a_program.py
hints:
  - Use `subprocess.run([cmd, *args], executable=exe)` so `argv[0]` matches what the user typed.
  - When a command contains `/`, check `os.path.isfile(cmd) and os.access(cmd, os.X_OK)` directly.
  - |-
    ```python
    exe = find_executable(cmd)
    if exe is None:
        print(f"{cmd}: command not found")
    else:
        subprocess.run([cmd, *args], executable=exe)
    ```
ref_files:
  - app/main.py
check:
  question: Why must `cd` be implemented as a shell builtin rather than spawned via `subprocess.run`?
  options:
    - Python forbids launching `cd`
    - A child process can only change its own working directory, which vanishes when the child exits
    - Builtins run faster on SSDs
  answer: 1
  explanation: Working directory is per-process OS state; changing it in a subprocess leaves the
    parent shell untouched.
---

Finding executables is only half the story — now your shell actually runs them as child processes and passes along their command-line arguments.

## Your task

When a command is not a builtin, locate it via `find_executable` (or direct path containing `/`), spawn it with `subprocess.run(..., executable=exe)`, wait for it to finish, and return to the `$ ` prompt.

## What you need to know

On POSIX systems, `execve` separates the **file path** (`executable`) from **`argv[0]`** (the name passed to the program). Passing `argv` with `executable=full_path` ensures a program inspecting `sys.argv[0]` sees the exact command name the user typed (e.g. `custom_exe`, not `/tmp/bin/custom_exe`).


## Builtin vs. external process execution

```text
User command ──► Builtin? ──(yes)──► Run inside shell process (e.g. cd, exit)
                    │
                   (no)──► Find in PATH ──► fork/exec child ──► wait for exit code
```

## Step by step

1. If `cmd` is not a builtin, call `exe = find_executable(cmd)`.
2. Also allow direct paths containing `/` (like `./script.sh` or `/bin/echo`).
3. If `exe` is `None`, print `f"{cmd}: command not found"`.
4. Otherwise run `subprocess.run(argv, executable=exe)`.

## Try it yourself

```bash
python -m app.main
$ ls -la
$ echo done
```

## Run the tests

```bash
python tester.py 8
```

## Common mistakes

- **Forgetting to flush stdout** — interactive prompts (`$ `) without a trailing newline buffer under pipes unless you call `sys.stdout.flush()`.
- **Printing trailing debug noise to stdout** — tests match stdout lines strictly; write diagnostics to `sys.stderr`.
- **Missing exit or unknown-command handling** — return `<cmd>: command not found` cleanly without crashing the REPL loop.
