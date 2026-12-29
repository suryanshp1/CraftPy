---
order: 35
id: multi-argument-completions
title: Multi-argument completions
difficulty: easy
extension: filename-completion
estimate: 10
concepts:
  - filename-completion
  - multi-argument
test: test_35_multi_argument_completions.py
hints:
  - Make sure `buf.extend(addition)` appends only the missing suffix rather than overwriting earlier
    arguments.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_35_multi_argument_completions.py`.
ref_files:
  - app/main.py
---

Commands frequently take more than one file argument. Completion should work on the second, third, and any subsequent argument.

## Your task

Verify that filename completion works cleanly for any argument index (e.g. `cat first.txt sec<TAB>`).

## What you need to know

In `_split_completion_context()`, any token after index 0 (or any position after trailing whitespace) is treated as an argument position with `word = parts[-1]` (or `""` after space).

## Step by step

1. Double-check that you complete only the final word and preserve everything before it on the line.

## Try it yourself

```bash
python -m app.main
$ echo file_a.txt file_b<TAB>
```

## Run the tests

```bash
python tester.py 35
```

## Common mistakes

- **Overwriting earlier words on the line** — append only the missing suffix after the cursor word so earlier commands and arguments remain intact.
- **Omitting trailing `/` for directories or space for files** — directory completions end with `/` without a trailing space so nested path completion can continue.
- **Matching hidden or non-existent prefixes incorrectly** — preserve the relative directory prefix (e.g., `sub/`) when building candidate filenames.
