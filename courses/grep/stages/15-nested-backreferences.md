---
order: 15
id: nested-backreferences
title: Nested Backreferences
difficulty: hard
extension: backreferences
estimate: 25
concepts:
- nested groups
- recursion
- backreferences
test: test_15_nested_backreferences.py
hints:
- Assign `gid = self.group_count` **before** recursively parsing the group body so outer groups get lower
  IDs than inner groups.
- In `after_group`, use `dict(new_caps)` (not `caps`) so captures made **inside** the group are preserved
  when the outer group finishes!
ref_files:
- app/main.py
---

Groups can contain other groups — and even reference those inner groups before the outer
group closes! Consider `('(cat) and \2') is the same as \1`:

- Group 1 is `('(cat) and \2')` -> `"'cat and cat'"`
- Group 2 is `(cat)` -> `"cat"`

## Your task

Support nested capturing groups and backreferences both inside and outside the outer group,
including patterns like `(([abc]+)-([def]+)) is \1, not ([^xyz]+), \2, or \3`.

## What you need to know

Two subtle details make nested backreferences work flawlessly:

1. **Numbering**: assign `gid` when seeing `(`, *before* recursing into `parse_alt()`.
2. **Capture propagation**: when the outer group finishes in `after_group(new_pos, new_caps)`,
   copy `new_caps` (which holds the inner groups' captures) and add `updated[outer_gid]`.
   Never overwrite with the old `caps` from before the group started!

## Step by step

1. Check your `parse_atom()` increments `self.group_count` before calling `parse_alt()`.
2. Check your `after_group()` builds `updated = dict(new_caps)` and sets
   `updated[node.group_id] = text[start:new_pos]`.
3. Run the tests for all nested cases.

## Try it yourself

```bash
echo -n "'cat and cat' is the same as 'cat and cat'" | python -m app.main -E "('(cat) and \2') is the same as \1"
echo $?   # 0
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `dict(caps)` instead of `dict(new_caps)`** — that throws away inner captures `\2`
  and `\3` as soon as group 1 closes!
- **Computing `text[start:new_pos]` wrong** — make sure `start` is captured in the outer
  closure before recursing into `node.body`.
