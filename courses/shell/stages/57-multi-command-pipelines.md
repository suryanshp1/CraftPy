---
order: 57
id: multi-command-pipelines
title: Multi-command pipelines
difficulty: hard
extension: pipelines
estimate: 25
concepts:
  - pipelines
  - multi-stage
  - file-descriptors
test: test_57_multi_command_pipelines.py
hints:
  - Test mixing builtins and external commands across 3+ stages.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_57_multi_command_pipelines.py`.
ref_files:
  - app/main.py
---

Generalizing from 2 commands to *N* commands turns a special case into a clean loop.

## Your task

Support arbitrary-length pipelines `cmd1 | cmd2 | cmd3 | ... | cmdN` with any mix of external programs and builtins.

## What you need to know

Create `n - 1` pipes: stage `i` reads from `pipes[i - 1][0]` (if `i > 0`) and writes to `pipes[i][1]` (if `i < n - 1`). Closing every parent fd immediately after launching stage `i` prevents deadlocks at any pipeline depth.

## Step by step

1. Create `pipes = [os.pipe() for _ in range(n - 1)]`.
2. Loop over `enumerate(commands)`, wiring `in_fd` and `out_fd`.
3. Close parent copies after spawning each stage, then join threads and wait on all procs.

## Try it yourself

```bash
python -m app.main
$ echo 'a b c' | tr ' ' '\n' | sort -r | head -n 1
```

## Run the tests

```bash
python tester.py 57
```

## Common mistakes

- **Deadlocking by leaving write ends open** — close unused pipe file descriptors in both the parent and child processes so readers receive EOF.
- **Running builtins in the wrong process context** — pipe-connected builtins must write into the stage's pipe rather than the terminal's stdout.
- **Waiting for stage 1 before starting stage 2** — launch all pipeline stages concurrently so large streams do not fill the OS pipe buffer.
