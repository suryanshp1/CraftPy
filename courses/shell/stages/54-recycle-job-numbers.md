---
order: 54
id: recycle-job-numbers
title: Recycle job numbers
difficulty: easy
extension: background-jobs
estimate: 10
concepts:
  - jobs
  - job-ids
test: test_54_recycle_job_numbers.py
hints:
  - Check that if job 1 finishes while job 2 stays running, the next background job gets `[1]`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_54_recycle_job_numbers.py`.
ref_files:
  - app/main.py
---

Once job 1 finishes and is reaped, you should not keep counting to infinity forever — job numbers should be recycled.

## Your task

Allocate the smallest positive integer (`1, 2, 3, ...`) not currently present in `self.jobs`.

## What you need to know

A simple loop `job_id = 1; while job_id in self.jobs: job_id += 1` recycles freed IDs cleanly both when all jobs finish and when an earlier job finishes before a later one.

## Step by step

1. Replace any monotonic counter with `_allocate_job_id()` finding the smallest unused positive integer.

## Try it yourself

```bash
python -m app.main
$ sleep 0.1 &
(wait, reap)
$ sleep 1 &  # gets [1]
```

## Run the tests

```bash
python tester.py 54
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
