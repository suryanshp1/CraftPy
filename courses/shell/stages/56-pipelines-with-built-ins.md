---
order: 56
id: pipelines-with-built-ins
title: Pipelines with built-ins
difficulty: hard
extension: pipelines
estimate: 30
concepts:
  - pipelines
  - builtins
  - threading
test: test_56_pipelines_with_built_ins.py
hints:
  - Wrap `out_fd` with `os.fdopen(out_fd, "w", closefd=True)` so Python handles closing the
    underlying OS fd.
  - Do NOT let `exit` inside a pipeline kill the parent shell.
ref_files:
  - app/main.py
---

In real shells, builtins like `echo`, `type`, `pwd`, and `history` can sit anywhere in a pipeline — left, right, or both!

## Your task

Support builtins on either side of `|` (e.g. `echo hello | tr a-z A-Z`, `type echo | cat`).

## What you need to know

Run each builtin stage in a `threading.Thread`, wrapping its `out_fd` with `os.fdopen(out_fd, "w", closefd=True)` and closing `in_fd` when unused. Closing `out_stream` in `finally:` guarantees EOF reaches the downstream process immediately.

## Step by step

1. For any pipeline stage whose command is in `BUILTINS`, launch a thread running `self.run_builtin(...)`.
2. Ensure `in_fd` is closed and `out_stream` is closed in `finally:`.
3. Join all builtin threads alongside waiting for subprocesses.

## Try it yourself

```bash
python -m app.main
$ echo hello world | wc -w
```

## Run the tests

```bash
python tester.py 56
```

## Common mistakes

- **Deadlocking by leaving write ends open** — close unused pipe file descriptors in both the parent and child processes so readers receive EOF.
- **Running builtins in the wrong process context** — pipe-connected builtins must write into the stage's pipe rather than the terminal's stdout.
- **Waiting for stage 1 before starting stage 2** — launch all pipeline stages concurrently so large streams do not fill the OS pipe buffer.
