---
order: 6
id: implement-the-bash-tool
title: Implement the bash tool
difficulty: easy
extension: base
estimate: 20
concepts:
- subprocess
- stdout
- stderr
- timeouts
test: test_06_bash_tool.py
hints:
- Advertise a `Bash` tool with required string parameter `command`.
- Use `subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)`.
- Return both `cp.stdout` and `cp.stderr` so the model can diagnose failing commands.
ref_files:
- app/main.py
check:
  question: What are the two biggest operational risks of a naive `subprocess.run(..., shell=True)`
    Bash tool in a coding agent?
  options:
    - Hanging forever without a timeout and executing destructive/injected shell commands without
      sandboxing or approval
    - Stdout cannot contain newlines
    - Subprocesses always bypass the current working directory
  answer: 0
  explanation: Real coding agents enforce timeouts, output truncation, working-directory checks, and
    permission/sandbox boundaries.
---

With `Read`, `Write`, and `Bash`, your agent has reached the classic "minimal coding agent"
triad: it can inspect files, edit them, run tests, inspect tracebacks, and iterate until the
build passes.

## Your task

1. Advertise a `Bash` tool in `tools` with required string parameter `command`.
2. Execute the command using `subprocess.run(..., shell=True, capture_output=True, text=True, timeout=30)`.
3. Return stdout and stderr combined so the model sees both normal output and error messages.
   If both are empty and the exit code is non-zero, return a message containing the exit code.

## Handling failures cleanly

Never let a non-zero exit code crash the agent loop! A failing pytest run or syntax error is
the *most valuable* signal an agent gets. Always return the output string (without calling
`check=True`) so the model can read the error and fix its code.

## Step by step

1. Define `BASH_TOOL` and add it to the advertised `tools` list.
2. Implement `_exec_bash(args)` catching `subprocess.TimeoutExpired` and general `Exception`.
3. Wire `if name == "Bash":` in your tool dispatcher.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `check=True`** — raises `CalledProcessError` and kills your agent before the model
  can read stderr.
- **Dropping `stderr`** — returning only `stdout` hides compiler errors and tracebacks from
  the model.
- **Omitting `timeout`** — a hung command would stall your agent indefinitely.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 6
python tester.py 6
```

Use `python tester.py -v 6` if you want the full pytest assertion diff.
