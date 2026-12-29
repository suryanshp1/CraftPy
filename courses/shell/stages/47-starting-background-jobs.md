---
order: 47
id: starting-background-jobs
title: Starting background jobs
difficulty: medium
extension: background-jobs
estimate: 25
concepts:
  - background-jobs
  - Popen
  - ampersand
test: test_47_starting_background_jobs.py
hints:
  - Do NOT call `proc.wait()` when starting a background job.
  - Remember to print the exact format `[1] <pid>`.
ref_files:
  - app/main.py
---

Ending a command with `&` tells the shell to start the process **without waiting** for it to finish, returning the prompt immediately.

## Your task

When a line ends with unquoted `&`, spawn the process in the background with `subprocess.Popen`, record it in `self.jobs`, print `[<job_id>] <pid>`, and return `$ ` right away.

## What you need to know

Use `stdin=subprocess.DEVNULL` for background jobs so they do not compete with your shell for keyboard input. Store a `Job` dataclass holding `job_id`, `pid`, `proc`, and `command`.

## Step by step

1. Emit operator token `&` in your lexer when unquoted.
2. If the final token is `&`, strip it and mark `is_background = True`.
3. Spawn via `subprocess.Popen(..., stdin=subprocess.DEVNULL)` without calling `.wait()`.
4. Print `f"[{job_id}] {proc.pid}"` and return to the prompt.

## Try it yourself

```bash
python -m app.main
$ sleep 2 &
```

## Run the tests

```bash
python tester.py 47
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
