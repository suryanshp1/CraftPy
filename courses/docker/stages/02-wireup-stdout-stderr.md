---
order: 2
id: wireup-stdout-stderr
title: Wireup stdout & stderr
difficulty: easy
extension: base
estimate: 15
concepts:
  - stdout
  - stderr
  - file descriptors
  - streams
test: test_02_stdout_stderr.py
hints:
  - By default, `subprocess.run([command, *cmd_args])` inherits the parent's `stdout` and `stderr`
    directly — no piping needed.
  - Remove any leftover `print(...)` debug messages from `main()` — anything written to `stdout`
    mixes with the container's output.
  - If you *did* pass `capture_output=True`, forward `completed.stdout` to
    `sys.stdout.buffer.write(...)` and `completed.stderr` to `sys.stderr.buffer.write(...)` without
    adding extra newlines.
ref_files:
  - app/main.py
check:
  question: Why should container `stdout` and `stderr` remain separate streams instead of merging into one?
  options:
    - Python cannot print stderr in subcommands
    - Callers often pipe stdout data (e.g., JSON) while keeping diagnostics on stderr uncorrupted
    - Linux enforces a smaller buffer on merged streams
  answer: 1
  explanation: Preserving separate stdout and stderr file descriptors matches POSIX tools and prevents
    error text from corrupting piped output.
---

When someone runs `docker run myimg cmd | grep foo`, they expect **only** the child process's
output on `stdout` and its warnings/errors on `stderr` — never merged together, and never
polluted with debug logs from the runtime itself.

## Your task

Ensure that `python -m app.main run <image> <command> [args...]`:

- forwards everything the child writes to `stdout` to your process's `stdout`, byte-for-byte,
- forwards everything the child writes to `stderr` to your process's `stderr`, byte-for-byte,
- prints **no** extra banners, debug lines, or trailing newlines of its own.

## What you need to know

Every Unix and Windows process starts with three standard streams:

| FD | Name | Purpose |
|----|------|---------|
| `0` | `stdin` | Input bytes from the user or a pipe |
| `1` | `stdout` | Normal program output (safe to pipe into another tool) |
| `2` | `stderr` | Diagnostics, errors, and progress logs |

When you call `subprocess.run([command, *cmd_args])` **without** `capture_output=True`, the
operating system lets the child process inherit your exact `stdin`, `stdout`, and `stderr`
file descriptors. That is both faster and safer than capturing into memory:

- large outputs stream immediately without buffering megabytes in RAM,
- `stdout` and `stderr` stay strictly separate,
- there is zero risk of adding a stray `\n` with `print()`.

## Step by step

1. Remove any debug `print()` calls written to `stdout` in `app/main.py`.
2. Make sure `subprocess.run` does **not** merge `stderr=subprocess.STDOUT`.
3. Leave `stdout`/`stderr` inherited (default), or if you capture them, write exact bytes via
   `sys.stdout.buffer.write(...)` and `sys.stderr.buffer.write(...)` and flush.

## Try it yourself

```bash
python -m app.main run local/test python3 -c "import sys; sys.stdout.write('out\n'); sys.stderr.write('err\n')" >out.txt 2>err.txt
```

`out.txt` should contain only `out` and `err.txt` should contain only `err`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Printing `"Running container..."` to `stdout`** — runtime diagnostics belong on `stderr`
  (or behind a `--verbose` flag), never mixed into the container's `stdout`.
- **Using `print(res.stdout)`** — `print()` appends an extra newline even when the child wrote
  no trailing newline (`line-1\nline-2`).
- **Setting `stderr=subprocess.STDOUT`** — collapses both streams into `stdout`.
