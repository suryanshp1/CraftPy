---
order: 46
id: the-jobs-builtin
title: The jobs builtin
difficulty: easy
extension: background-jobs
estimate: 10
concepts:
  - jobs
  - builtins
test: test_46_the_jobs_builtin.py
hints:
  - Keep `jobs` silent when the job table is empty.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_46_the_jobs_builtin.py`.
ref_files:
  - app/main.py
---

Before starting background processes, add the `jobs` builtin that will inspect them.

## Your task

Add `jobs` to `BUILTINS`. When no background jobs are running, `jobs` prints nothing.

## What you need to know

Keep `self.jobs: dict[int, Job]` and `self.job_order: list[int]` on your shell instance. Adding `jobs` to `BUILTINS` ensures `type jobs` reports `jobs is a shell builtin`.

## Step by step

1. Add `"jobs"` to `BUILTINS`.
2. Add `_builtin_jobs()` which prints nothing when `self.jobs` is empty.

## Try it yourself

```bash
python -m app.main
$ type jobs
$ jobs
```

## Run the tests

```bash
python tester.py 46
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
