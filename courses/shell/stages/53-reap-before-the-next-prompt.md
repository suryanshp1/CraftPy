---
order: 53
id: reap-before-the-next-prompt
title: Reap before the next prompt
difficulty: medium
extension: background-jobs
estimate: 15
concepts:
  - jobs
  - reaping
  - prompt
test: test_53_reap_before_the_next_prompt.py
hints:
  - Running `reap_jobs()` before reading the prompt means pressing Enter on a blank line shows
    `[1]+  Done ...`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_53_reap_before_the_next_prompt.py`.
ref_files:
  - app/main.py
---

Real shells do not make you run `jobs` just to discover a background task finished — they announce completed jobs right before printing the next prompt.

## Your task

Before printing each `$ ` prompt, reap any completed background jobs and print their `Done` lines.

## What you need to know

Calling `self.reap_jobs()` at the top of the REPL loop (even after an empty Enter press) keeps zombie processes from lingering and notifies the user right away.

## Step by step

1. Add a `reap_jobs()` method that mirrors the `Done` logic from `_builtin_jobs()`.
2. Call `self.reap_jobs()` immediately before `self.read_line(PROMPT)` in `run()`.

## Try it yourself

```bash
python -m app.main
$ sleep 0.1 &
(wait 0.3s, press Enter)
```

## Run the tests

```bash
python tester.py 53
```

## Common mistakes

- **Waiting synchronously on `&` commands** — start background jobs without blocking the prompt so the shell returns to `$ ` immediately.
- **Forgetting to strip `&` from `argv`** — remove the trailing `&` token before spawning the subprocess.
- **Not reaping finished jobs before prompting** — poll child processes (`poll()`), print done notices once, and recycle freed job numbers accurately.
