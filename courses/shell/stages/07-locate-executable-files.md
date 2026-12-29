---
order: 7
id: locate-executable-files
title: Locate executable files
difficulty: medium
extension: base
estimate: 20
concepts:
  - PATH
  - permissions
  - os.access
test: test_07_locate_executable_files.py
hints:
  - Remember to check both `os.path.isfile(p)` and `os.access(p, os.X_OK)` — directories also have
    `+x` on POSIX!
  - Return on the first directory match so `PATH` precedence is respected.
  - |-
    ```python
    def find_executable(name):
        for d in os.environ.get("PATH", "").split(os.pathsep):
            if not d: continue
            p = os.path.join(d, name)
            if os.path.isfile(p) and os.access(p, os.X_OK):
                return p
        return None
    ```
ref_files:
  - app/main.py
check:
  question: When scanning `PATH` directories for `mycmd`, what two conditions must a matching file satisfy?
  options:
    - It exists as a regular file (or non-dir) AND has execute permission (`os.X_OK`), picking the
      first match in PATH order
    - It must end in `.py`
    - It must be the newest file across all PATH entries
  answer: 0
  explanation: PATH order defines precedence, and non-executable files (or directories) must be skipped.
---

When a command is not a builtin, the shell searches the directories listed in the `PATH` environment variable for an executable file with that name.

## Your task

Extend `type` to search `PATH` in order. Skip files that are not executable. Print `<cmd> is <full_path>` if found, else `<cmd>: not found`.

## What you need to know

`os.environ.get("PATH", "")` contains directories separated by `os.pathsep` (`:` on macOS/Linux). A valid command must be a regular file (`os.path.isfile`) AND have execute permission (`os.access(path, os.X_OK)`). Checking `X_OK` prevents matching non-executable text files with the same name.

## Step by step

1. Write a helper `find_executable(name)` that iterates over `PATH.split(os.pathsep)`.
2. For each directory, check `os.path.isfile(candidate) and os.access(candidate, os.X_OK)`.
3. Return the first matching full path, or `None`.
4. Call `find_executable` inside `type` when the name is not in `BUILTINS`.

## Try it yourself

```bash
python -m app.main
$ type ls
$ type python3
```

## Run the tests

```bash
python tester.py 7
```

## Common mistakes

- **Forgetting to flush stdout** — interactive prompts (`$ `) without a trailing newline buffer under pipes unless you call `sys.stdout.flush()`.
- **Printing trailing debug noise to stdout** — tests match stdout lines strictly; write diagnostics to `sys.stderr`.
- **Missing exit or unknown-command handling** — return `<cmd>: command not found` cleanly without crashing the REPL loop.
