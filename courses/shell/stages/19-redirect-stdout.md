---
order: 19
id: redirect-stdout
title: Redirect stdout
difficulty: medium
extension: redirection
estimate: 20
concepts:
  - redirection
  - stdout
  - file-descriptors
test: test_19_redirect_stdout.py
hints:
  - Check that `>` is NOT inside single or double quotes before treating it as an operator.
  - Opening with `"w"` automatically creates the file if missing and truncates it if it already
    exists.
  - Don't forget to redirect builtins like `echo` and `type` as well as external programs.
ref_files:
  - app/main.py
---

Programs write normal output to **file descriptor 1 (stdout)**. The `>` (and `1>`) operator redirects stdout into a file instead of the terminal.

## Your task

Support `>` and `1>` to redirect stdout to a file (creating or truncating it). Works for both builtins and external commands.

## What you need to know

Treat unquoted `>` and `1>` as operator tokens in your lexer (remember: `echo ">"` must stay a literal string!). Open the target file in `"w"` mode and pass it as `stdout=` for subprocesses or write target for builtins. Remember to close the file afterwards.

## Step by step

1. Mark tokens as `(text, is_op)` in your tokenizer.
2. Emit operator tokens for unquoted `>` and `1>`.
3. Parse `> file` / `1> file` out of `argv` into `stdout_path`, `stdout_append=False`.
4. Pass the opened file to both builtins and external commands.

## Try it yourself

```bash
python -m app.main
$ echo hello > out.txt
$ cat out.txt
```

## Run the tests

```bash
python tester.py 19
```

## Common mistakes

- **Forgetting to create or truncate target files** — use `"w"` for `>` / `2>` and `"a"` for `>>` / `2>>` so empty output still creates the file.
- **Leaving redirection tokens in `argv`** — strip `>`, `1>`, `2>`, `>>`, `2>>` and their filename before invoking builtins or external commands.
- **Closing parent `stdin`/`stdout`/`stderr`** — redirect only the command's file handles and keep the shell's REPL descriptors intact.
