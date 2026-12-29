---
order: 9
id: pass-arguments-to-a-skill
title: Pass arguments to a skill
difficulty: easy
extension: skills
estimate: 20
concepts:
- templates
- $ARGUMENTS
- positional parameters
- shlex
test: test_09_skill_args.py
hints:
- Replace `$ARGUMENTS` with the full trailing argument string after `/skill-name`.
- Split arguments with `shlex.split(args)` and replace `$1`, `$2`, ... `$9` with word-boundary regex `rf'\${idx}\b'`.
- 'If the skill body contains neither `$ARGUMENTS` nor `$1..$9`, append `ARGUMENTS: <args>` at the end.'
ref_files:
- app/main.py
check:
  question: Why use `shlex.split()` instead of `str.split()` when extracting positional arguments
    `$1..$9` for a skill?
  options:
    - Quoted arguments like `"hello world"` stay together as one token instead of breaking into
      separate positional parameters
    - "`str.split()` cannot handle ASCII characters"
    - "`shlex.split()` automatically validates JSON schemas"
  answer: 0
  explanation: Shell-aware splitting matches user expectations when passing multi-word strings, flags,
    or filenames with spaces.
---

Static checklists are useful, but reusable workflows become far more powerful when they
accept **arguments** — for example `/explain consistent hashing` or `/migrate auth.py auth_v2.py`.

## Your task

Update `render_skill(skill, args)` to substitute:

1. `$ARGUMENTS` → the full argument string (trimmed).
2. `$1`, `$2`, ..., `$9` → individual whitespace-separated tokens (parsed with `shlex.split`).
3. If the body has **no** argument placeholders and `args` is non-empty, append
   `\n\nARGUMENTS: {args}`.

## Example

Given `SKILL.md`:

```markdown
---
name: migrate
description: Migrate source to target.
---

Convert module $1 into $2 keeping tests green.
```

Running `/migrate auth.py auth_v2.py` renders:

```text
Convert module auth.py into auth_v2.py keeping tests green.
```

## Step by step

1. Extract the text following `/<skill-name>` as `remaining`.
2. Perform `$ARGUMENTS` and `$1..$9` substitution inside `render_skill(skill, args)`.
3. Pass `remaining` as the `user` message (or a fallback like `"Apply: <skill>"` if empty).

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `str.replace("$1", ...)`** — naive replacement accidentally mangles `$10` or
  backslashes in replacement strings. Use `re.sub(rf"\${idx}\b", lambda _m, v=value: v, body)`.
- **Leaving raw `$ARGUMENTS` behind** — if `args` is empty, replace `$ARGUMENTS` with `""`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 9
python tester.py 9
```

Use `python tester.py -v 9` if you want the full pytest assertion diff.
