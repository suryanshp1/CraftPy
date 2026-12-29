---
order: 55
id: dual-command-pipeline
title: Dual-command pipeline
difficulty: hard
extension: pipelines
estimate: 30
concepts:
  - pipelines
  - os.pipe
  - concurrency
test: test_55_dual_command_pipeline.py
hints:
  - Always close parent copies of pipe fds immediately after spawning.
  - Do NOT run `cmd1` to completion before starting `cmd2` — big outputs can deadlock if the pipe
    buffer fills!
ref_files:
  - app/main.py
---

Pipelines (`|`) are the superpower of Unix shells: connect the stdout of one command straight into the stdin of the next without touching disk.

## Your task

Support dual-command pipelines `cmd1 | cmd2` where both commands run concurrently and the shell waits for both to finish.

## What you need to know

Call `r_fd, w_fd = os.pipe()` to get a read/write file-descriptor pair. Pass `stdout=w_fd` to `cmd1` and `stdin=r_fd` to `cmd2`. **Crucial:** close the parent shell's copies of `r_fd` and `w_fd` right after spawning both processes — otherwise `cmd2` will hang forever waiting for EOF!

## Step by step

1. Emit operator token `|` in your lexer when unquoted.
2. Split tokens on `|` into a list of `Command` objects.
3. Create a pipe with `os.pipe()`, launch both `Popen` processes concurrently, close parent pipe fds, and wait for both.

## Try it yourself

```bash
python -m app.main
$ printf 'c\na\nb\n' | sort
```

## Run the tests

```bash
python tester.py 55
```

## Common mistakes

- **Deadlocking by leaving write ends open** — close unused pipe file descriptors in both the parent and child processes so readers receive EOF.
- **Running builtins in the wrong process context** — pipe-connected builtins must write into the stage's pipe rather than the terminal's stdout.
- **Waiting for stage 1 before starting stage 2** — launch all pipeline stages concurrently so large streams do not fill the OS pipe buffer.
