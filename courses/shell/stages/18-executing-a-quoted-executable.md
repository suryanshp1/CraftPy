---
order: 18
id: executing-a-quoted-executable
title: Executing a quoted executable
difficulty: medium
extension: quoting
estimate: 15
concepts:
  - quoting
  - executables
  - PATH
test: test_18_executing_a_quoted_executable.py
hints:
  - Never re-split `cmd` on spaces after tokenizing.
  - Make sure `subprocess.run(argv, executable=exe)` does NOT use `shell=True`.
ref_files:
  - app/main.py
---

Because your tokenizer handles quotes uniformly for every token, the **command name itself** (`argv[0]`) can contain spaces or quotes too!

## Your task

Make sure quoted executable names like `'my exe' arg` and `"exe \"1\"" arg` are located and executed properly.

## What you need to know

Since you tokenize the entire line before splitting into `cmd = argv[0]` and `args = argv[1:]`, quoted command names work automatically as long as `find_executable` handles spaces/quotes in filenames.

## Step by step

1. Verify `cmd = tokens[0]` comes directly from your quote-aware tokenizer.
2. Pass `argv` and `executable=exe` to `subprocess.Popen`/`subprocess.run`.

## Try it yourself

```bash
python -m app.main
$ 'exe with spaces' hello
```

## Run the tests

```bash
python tester.py 18
```

## Common mistakes

- **Using `str.split()` instead of a stateful lexer** — whitespace inside quotes and backslash-escaped spaces must stay inside the same argument token.
- **Interpreting backslashes inside single quotes** — single quotes preserve every character literally until the closing `'`.
- **Dropping empty quoted strings** — arguments like `""` or `''` still produce an empty string token in `argv`.
