---
order: 52
id: reap-multiple-jobs
title: Reap multiple jobs
difficulty: medium
extension: background-jobs
estimate: 15
concepts:
  - jobs
  - reaping
test: test_52_reap_multiple_jobs.py
hints:
  - Compute `_job_markers()` BEFORE deleting finished jobs so `+`/`-` stay accurate.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_52_reap_multiple_jobs.py`.
ref_files:
  - app/main.py
---

Make sure multiple completed jobs are all reported in ascending job-ID order and cleaned up together.

## Your task

When several background jobs finish before `jobs` is called, report every completed job as `Done` and remove them all.

## What you need to know

Iterate over `sorted(self.jobs)` and collect all completed IDs into `done_ids` before deleting them — never mutate a dict while iterating over it.

## Step by step

1. Collect `done_ids` in a list while printing `Done`.
2. Delete each `jid` in `done_ids` after the loop ends.

## Try it yourself

```bash
python -m app.main
$ sleep 0.1 &
$ sleep 0.1 &
(wait)
$ jobs
```

## Run the tests

```bash
python tester.py 52
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
