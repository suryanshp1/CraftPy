---
order: 51
id: reap-one-job
title: Reap one job
difficulty: medium
extension: background-jobs
estimate: 20
concepts:
  - jobs
  - reaping
  - poll
test: test_51_reap_one_job.py
hints:
  - Do not include the trailing `&` on `Done` lines.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_51_reap_one_job.py`.
ref_files:
  - app/main.py
---

Once a background process exits, the OS holds its exit status until the parent **reaps** it with `wait`/`poll`. Your shell reports the job as `Done` and removes it from the table.

## Your task

When a background job finishes, running `jobs` prints `[1]+  Done                    <cmd>` and removes it so future `jobs` calls do not show it again.

## What you need to know

Calling `job.proc.poll()` both checks whether the child exited AND reaps the zombie process on POSIX. Pop finished IDs from `self.jobs` and `self.job_order` after reporting them.

## Step by step

1. Inside `_builtin_jobs()`, collect any `jid` where `job.proc.poll() is not None`.
2. Print `f"[{jid}]{marker}  Done                    {job.command}"`.
3. Remove those IDs from `self.jobs` and `self.job_order`.

## Try it yourself

```bash
python -m app.main
$ sleep 0.2 &
(wait 0.4s)
$ jobs
$ jobs
```

## Run the tests

```bash
python tester.py 51
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
