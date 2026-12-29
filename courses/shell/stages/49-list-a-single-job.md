---
order: 49
id: list-a-single-job
title: List a single job
difficulty: medium
extension: background-jobs
estimate: 15
concepts:
  - jobs
  - listing
test: test_49_list_a_single_job.py
hints:
  - Check `job.proc.poll() is None` to distinguish running jobs from completed ones.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_49_list_a_single_job.py`.
ref_files:
  - app/main.py
---

Users check `jobs` to see what is still running in the background.

## Your task

When one background job is running, `jobs` prints `[1]+  Running                 <cmd> &`.

## What you need to know

The `+` marker indicates the **current** (most recently started) job. Standard POSIX shells display the status column (`Running`) padded neatly before the command string with trailing `&`.

## Step by step

1. In `_builtin_jobs()`, iterate over `sorted(self.jobs)`.
2. For a job where `job.proc.poll() is None`, print `f"[{jid}]{marker}  Running                 {job.command} &"`.

## Try it yourself

```bash
python -m app.main
$ sleep 2 &
$ jobs
```

## Run the tests

```bash
python tester.py 49
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
