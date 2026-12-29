---
order: 48
id: printing-background-job-output
title: Printing background job output
difficulty: medium
extension: background-jobs
estimate: 15
concepts:
  - background-jobs
  - stdout
test: test_48_printing_background_job_output.py
hints:
  - Pass `stdin=subprocess.DEVNULL`, but leave `stdout` and `stderr` inherited when not redirected.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_48_printing_background_job_output.py`.
ref_files:
  - app/main.py
---

A background job inherits the shell's stdout/stderr so its output still shows up on the terminal (unless redirected).

## Your task

Verify that output printed by a background job appears in the terminal while the shell remains responsive.

## What you need to know

Leaving `stdout=None` and `stderr=None` in `subprocess.Popen` makes the child inherit the shell's terminal descriptors directly.

## Step by step

1. Pass `stdout=stdout_f if stdout_f is not None else None` and similarly for `stderr`.
2. Do not pipe/swallow background job output unless redirected.

## Try it yourself

```bash
python -m app.main
$ (sleep 0.2; echo bg_done) &
```

## Run the tests

```bash
python tester.py 48
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
