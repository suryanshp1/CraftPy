---
order: 8
id: end-of-string-anchor
title: End of string anchor
difficulty: medium
extension: base
estimate: 15
concepts:
  - anchors
  - zero-width assertions
test: test_08_end_anchor.py
hints:
  - Represent `$` as an `AnchorEnd` node that consumes 0 characters and succeeds only when `pos ==
    len(text)`.
  - Combining `^` and `$` (`^cat$`) checks an exact full-line match with no extra code!
ref_files:
  - app/main.py
check:
  question: When does the end anchor `$` succeed during recursive matching?
  options:
    - Whenever at least 1 character remains
    - Only when the current input position equals `len(input_line)`
    - Only after a newline character `\n`
  answer: 1
  explanation: In line-by-line grep, `$` matches zero characters right at the end of the line (`pos ==
    len(line)`).
---

The end-of-line anchor `$` is the mirror image of `^`. It consumes zero characters and
matches only when the cursor is right at the end of the line (`pos == len(text)`).

## Your task

Support `$` so `dog$` matches `"dog"` and `"hotdog"` but rejects `"dogs"`, and `^cat$`
matches only `"cat"`.

## What you need to know

Be sure your outer search loop runs `for pos in range(len(text) + 1):` (inclusive of
`len(text)`), so zero-width patterns anchored with `$` can match at the very end of the
string.

## Step by step

1. Parse `$` (outside `[...]`) into an `AnchorEnd()` node.
2. In your matcher, succeed when `pos == len(text)` without advancing `pos`.
3. Strip trailing `\n` from input lines before matching so `"dog\n"` matches `"dog$"`.

## Try it yourself

```bash
echo -n "hotdog" | python -m app.main -E 'dog$'
echo $?   # 0

echo -n "dogs" | python -m app.main -E 'dog$'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting to strip the trailing newline** — `echo "dog"` adds `\n`; match against lines
  with `\n` stripped (`data.splitlines()`).
- **Stopping the outer loop at `len(text) - 1`** — `$` needs to be reachable at `len(text)`.
