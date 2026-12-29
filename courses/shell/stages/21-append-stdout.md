---
order: 21
id: append-stdout
title: Append stdout
difficulty: medium
extension: redirection
estimate: 15
concepts:
  - redirection
  - append
  - stdout
test: test_21_append_stdout.py
hints:
  - In your lexer, check `>>` before `>` so `>>` is not split into two `>` tokens.
  - Same for `1>>` before `1>`.
ref_files:
  - app/main.py
---

Sometimes you want to add new output to the end of an existing log file instead of erasing it. That is what `>>` and `1>>` do.

## Your task

Support `>>` and `1>>` to append stdout to a file (creating it if it does not exist).

## What you need to know

The only difference between `>` and `>>` is the file open mode: `"w"` truncates, while `"a"` seeks to the end and appends.

## Step by step

1. Recognize `>>` and `1>>` in your tokenizer (check for two `>` chars before matching single `>`).
2. Set `stdout_append = tok.text.endswith(">>")`.
3. Open the file with `"a" if cmd.stdout_append else "w"`.

## Try it yourself

```bash
python -m app.main
$ echo line1 > log.txt
$ echo line2 >> log.txt
$ cat log.txt
```

## Run the tests

```bash
python tester.py 21
```

## Common mistakes

- **Forgetting to create or truncate target files** — use `"w"` for `>` / `2>` and `"a"` for `>>` / `2>>` so empty output still creates the file.
- **Leaving redirection tokens in `argv`** — strip `>`, `1>`, `2>`, `>>`, `2>>` and their filename before invoking builtins or external commands.
- **Closing parent `stdin`/`stdout`/`stderr`** — redirect only the command's file handles and keep the shell's REPL descriptors intact.
