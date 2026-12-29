---
order: 50
id: list-multiple-jobs
title: List multiple jobs
difficulty: medium
extension: background-jobs
estimate: 15
concepts:
  - jobs
  - markers
test: test_50_list_multiple_jobs.py
hints:
  - Order output lines by ascending job ID (`sorted(self.jobs)`), while `+`/`-` follow recency
    (`self.job_order`).
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_50_list_multiple_jobs.py`.
ref_files:
  - app/main.py
---

With multiple background jobs running, POSIX shells mark the most recent job with `+`, the second most recent with `-`, and older jobs with a space.

## Your task

List multiple running jobs in ascending job-ID order with `+` on the most recent, `-` on the previous, and ` ` on older jobs.

## What you need to know

Maintain `self.job_order: list[int]` with newest at the end. `active[-1]` gets `+`, `active[-2]` gets `-`, and everything earlier gets `" "`.

## Step by step

1. Write `_job_markers()` mapping active job IDs to `+`, `-`, or `" "`.
2. Print jobs sorted by `job_id` ascending.

## Try it yourself

```bash
python -m app.main
$ sleep 3 &
$ sleep 3 &
$ sleep 3 &
$ jobs
```

## Run the tests

```bash
python tester.py 50
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
