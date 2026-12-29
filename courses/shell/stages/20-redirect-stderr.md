---
order: 20
id: redirect-stderr
title: Redirect stderr
difficulty: medium
extension: redirection
estimate: 20
concepts:
  - redirection
  - stderr
  - fd-2
test: test_20_redirect_stderr.py
hints:
  - Only treat `2>` as an operator when `2` is NOT already part of a preceding word (so `echo
    12>file` writes `12` to `file`).
  - Make sure stdout still appears in the terminal when only `2>` is specified.
ref_files:
  - app/main.py
---

Error messages travel on a separate stream: **file descriptor 2 (stderr)**. Redirecting `2>` sends errors to a file while keeping normal output on the terminal.

## Your task

Support `2>` to redirect stderr to a file (creating or truncating it) while leaving stdout on the terminal.

## What you need to know

Keeping stdout and stderr separate lets users save error logs without hiding normal output. Parse unquoted `2>` into `stderr_path`, `stderr_append=False` and pass it as `stderr=`.

## Step by step

1. Emit operator token `2>` when unquoted `2` starts a token and is immediately followed by `>`.
2. Parse `2> file` into `stderr_path`, `stderr_append=False`.
3. Wire `stderr=` for external commands and `err` stream for builtins (e.g. `cd`).

## Try it yourself

```bash
python -m app.main
$ ls /nonexistent 2> err.txt
$ cat err.txt
```

## Run the tests

```bash
python tester.py 20
```

## Common mistakes

- **Forgetting to create or truncate target files** — use `"w"` for `>` / `2>` and `"a"` for `>>` / `2>>` so empty output still creates the file.
- **Leaving redirection tokens in `argv`** — strip `>`, `1>`, `2>`, `>>`, `2>>` and their filename before invoking builtins or external commands.
- **Closing parent `stdin`/`stdout`/`stderr`** — redirect only the command's file handles and keep the shell's REPL descriptors intact.
