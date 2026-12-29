---
order: 13
id: single-backreference
title: Single Backreference
difficulty: hard
extension: backreferences
estimate: 25
concepts:
- capturing groups
- backreferences
- immutable state
test: test_13_single_backreference.py
hints:
- When matching `Group(gid, body)`, record `start = pos`, and in the continuation store a **copy** of
  `caps` with `updated[gid] = text[start:new_pos]`.
- When matching `Backref(gid)`, look up `captured = caps.get(gid)` and verify `text[pos:pos + len(captured)]
  == captured`.
ref_files:
- app/main.py
---

A **backreference** like `\1` matches the exact same substring that capturing group `1`
previously matched — not just the same pattern! For example, `(\w+) and \1` matches
`"cat and cat"` but rejects `"cat and dog"`.

## Your task

Support `\1` referencing the first capturing group `(...)`.

## What you need to know

Passing `caps: dict[int, str]` through your continuation and **copying** it before updating
prevents stale captures from leaking across backtracks:

```python
if isinstance(node, Group):
    start = pos
    def after_group(new_pos, new_caps):
        updated = dict(new_caps)
        updated[node.group_id] = text[start:new_pos]
        return cont(new_pos, updated)
    return match_node(node.body, text, pos, caps, after_group)
```

For `Backref(gid)`:

- If `gid` is not yet captured (`None`), fail the match.
- Otherwise compare `text[pos:pos + len(captured)] == captured` and continue from
  `pos + len(captured)`.

## Step by step

1. Add a `Backref(group_id)` AST node.
2. In `parse_escape()`, treat `\1`–`\9` as `Backref(int(digits))`.
3. Store captures in a copied dict when exiting `Group`.
4. Match `Backref` against `caps.get(node.group_id)`.

## Try it yourself

```bash
echo -n "cat and cat" | python -m app.main -E '(\w+) and \1'
echo $?   # 0

echo -n "cat and dog" | python -m app.main -E '(\w+) and \1'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Mutating a single shared `caps` dict** — backtracking leaves old values behind. Copy with
  `dict(new_caps)`.
- **Re-running the group's pattern instead of comparing the captured text** — `\1` checks
  exact text equality.
