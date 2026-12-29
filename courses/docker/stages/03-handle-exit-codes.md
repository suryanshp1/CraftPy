---
order: 3
id: handle-exit-codes
title: Handle exit codes
difficulty: easy
extension: base
estimate: 15
concepts:
  - exit codes
  - signals
  - POSIX 128+N
  - FileNotFoundError
test: test_03_exit_codes.py
hints:
  - "`completed = subprocess.run([command, *cmd_args])` exposes `completed.returncode`."
  - If the child exits with `42`, call `sys.exit(42)`. If it was killed by a signal on POSIX,
    `completed.returncode` is negative (e.g. `-15`); convert it with `128 +
    (-completed.returncode)`.
  - Catch `FileNotFoundError` and exit with `127` (standard POSIX 'command not found'), and
    `PermissionError` with `126` ('cannot execute').
ref_files:
  - app/main.py
check:
  question: If the containerized command exits with code `42`, what should your runtime exit with?
  options:
    - 0 (the runtime itself did not crash)
    - 1 (generic failure)
    - 42 (propagate the child exit code verbatim)
  answer: 2
  explanation: CI pipelines and shell scripts inspect the container exit code to distinguish success,
    errors, and signal kills.
---

CI pipelines, shell scripts, and Kubernetes all rely on a container's **exit code** to know
whether a job succeeded (`0`), failed (`1..125`), could not start (`126`/`127`), or was killed
by a signal (`128 + signal`).

## Your task

Propagate the exact termination status of the child process:

- Normal exit code `N` (e.g. `0`, `1`, `7`, `42`) → your program exits with `N`.
- Missing executable (`FileNotFoundError`) → print a short message to `stderr` and exit with `127`.
- Non-executable file (`PermissionError`) → print a short message to `stderr` and exit with `126`.
- On POSIX, child killed by signal `S` (negative `returncode` `-S`) → exit with `128 + S`.

## What you need to know

`subprocess.run()` returns a `CompletedProcess` whose `returncode` follows Python's convention:

- `>= 0`: the process exited normally with that exit code.
- `< 0` (POSIX only): the process was terminated by signal `-returncode` (for example, `SIGUSR1`
  or `SIGTERM`).

POSIX shells and Docker convert signal terminations into unsigned 8-bit exit codes using
`128 + signal_number`. For example, `SIGKILL` (9) becomes `137` — you have probably seen
`OOMKilled (exit code 137)` in Docker or Kubernetes before.

## Step by step

1. Wrap `subprocess.run(...)` in a `try`/`except`:
   - `FileNotFoundError` → write error to `sys.stderr`, `sys.exit(127)`.
   - `PermissionError` → write error to `sys.stderr`, `sys.exit(126)`.
2. Inspect `code = completed.returncode`.
3. If `code < 0`, set `code = 128 + (-code)`.
4. Call `sys.exit(code)`.

## Try it yourself

```bash
python -m app.main run local/test python3 -c "import sys; sys.exit(42)"
echo $?
# 42
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Ignoring `completed.returncode`** — `subprocess.run()` does *not* raise on non-zero exit
  codes unless `check=True`, so Python silently exits `0`.
- **Passing a negative number to `sys.exit()`** — `sys.exit(-10)` wraps modulo 256 to `246`
  instead of POSIX `128 + 10 = 138`.
- **Printing errors to `stdout`** — send `"command not found"` to `file=sys.stderr`.
