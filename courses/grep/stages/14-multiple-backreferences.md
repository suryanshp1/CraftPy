---
order: 14
id: multiple-backreferences
title: Multiple Backreferences
difficulty: medium
extension: backreferences
estimate: 15
concepts:
- group numbering
- backreferences
test: test_14_multiple_backreferences.py
hints:
- Number groups starting at `1` in the order their opening `(` appears.
- Keep `caps` keyed by integer `group_id` so `\1`, `\2`, `\3`, ... work identically.
ref_files:
- app/main.py
---

Patterns can capture several groups and refer back to each one independently using `\1`,
`\2`, `\3`, and so on.

## Your task

Support multiple capturing groups and backreferences in the same pattern, such as
`(\d+) (\w+) squares and \1 \2 circles`.

## What you need to know

If your parser increments `self.group_count` on every `(` and your matcher stores captures
in `caps[node.group_id]`, multiple backreferences work almost automatically! Just make sure
backreferences can appear in any order (for example `\2` before `\1`) and be reused multiple
times.

## Step by step

1. Confirm each `Group` gets a unique sequential `group_id` (`1`, `2`, `3`, ...).
2. Confirm `parse_escape()` parses `\1`, `\2`, ... into `Backref(int(digits))`.
3. Test mismatched pairs like `"3 red squares and 3 blue circles"`.

## Try it yourself

```bash
echo -n "3 red squares and 3 red circles" | python -m app.main -E '(\d+) (\w+) squares and \1 \2 circles'
echo $?   # 0

echo -n "3 red squares and 4 red circles" | python -m app.main -E '(\d+) (\w+) squares and \1 \2 circles'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Hardcoding only `\1`** — use `int(digits)` and index `caps` dynamically.
- **Assigning group IDs on `)` instead of `(`** — regex standards always number by opening
  parenthesis order.
