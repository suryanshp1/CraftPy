---
order: 34
id: filename-partial-completions
title: Partial completions
difficulty: hard
extension: filename-completion
estimate: 20
concepts:
  - filename-completion
  - LCP
test: test_34_partial_completions.py
hints:
  - Compare `len(lcp) > len(word)` where `word` includes any directory prefix like `sub/doc_`.
  - Test your behavior directly in `python -m app.main` and check trailing spaces, newlines, and
    exit behavior against `tests/test_34_partial_completions.py`.
ref_files:
  - app/main.py
---

Multiple files sharing a common prefix should complete up to their longest common prefix immediately.

## Your task

When multiple filename matches share an LCP longer than the typed prefix, extend to the LCP with no trailing space.

## What you need to know

Because your `read_line()` computes `longest_common_prefix([m[0] for m in matches])` uniformly for command and filename completions, partial filename completion reuses the exact same logic.

## Step by step

1. Verify `lcp` is computed over the full completion text `m[0]` (including `dir_prefix`).
2. Do not append space or slash on a partial match.

## Try it yourself

```bash
python -m app.main
$ cat doc_<TAB>
```

## Run the tests

```bash
python tester.py 34
```

## Common mistakes

- **Overwriting earlier words on the line** — append only the missing suffix after the cursor word so earlier commands and arguments remain intact.
- **Omitting trailing `/` for directories or space for files** — directory completions end with `/` without a trailing space so nested path completion can continue.
- **Matching hidden or non-existent prefixes incorrectly** — preserve the relative directory prefix (e.g., `sub/`) when building candidate filenames.
