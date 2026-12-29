---
order: 22
id: append-stderr
title: Append stderr
difficulty: medium
extension: redirection
estimate: 15
concepts:
  - redirection
  - append
  - stderr
test: test_22_append_stderr.py
hints:
  - Reuse the exact same helper logic as `1>>`, just targeting `stderr_path` and `stderr_append`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_22_append_stderr.py`.
ref_files:
  - app/main.py
---

Just like stdout, stderr can be appended with `2>>` so consecutive error messages accumulate in one file.

## Your task

Support `2>>` to append stderr to a file (creating it if it does not exist).

## What you need to know

Mirror your `1>>` handling for `2>>`: recognize it as an operator token, set `stderr_append = True`, and open the file with mode `"a"`.

## Step by step

1. Recognize `2>>` before `2>` in your tokenizer.
2. Set `stderr_append = True` and open with `"a"`.

## Try it yourself

```bash
python -m app.main
$ ls /nope1 2>> err.txt
$ ls /nope2 2>> err.txt
```

## Run the tests

```bash
python tester.py 22
```

## Common mistakes

- **Forgetting to create or truncate target files** — use `"w"` for `>` / `2>` and `"a"` for `>>` / `2>>` so empty output still creates the file.
- **Leaving redirection tokens in `argv`** — strip `>`, `1>`, `2>`, `>>`, `2>>` and their filename before invoking builtins or external commands.
- **Closing parent `stdin`/`stdout`/`stderr`** — redirect only the command's file handles and keep the shell's REPL descriptors intact.
