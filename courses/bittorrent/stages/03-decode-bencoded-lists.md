---
order: 3
id: decode-bencoded-lists
title: Decode bencoded lists
difficulty: easy
extension: base
estimate: 20
concepts:
  - bencode
  - lists
  - recursion
test: test_03_decode_lists.py
hints:
  - Lists start with `b'l'` and end with `b'e'`. Loop calling `decode_at(data, pos)` until you see
    `b'e'`.
  - Advance `pos` to the `next_idx` returned by each recursive call — never scan for the first
    `b'e'`, because nested integers and lists also end with `b'e'`.
  - |-
    ```python
    if data[idx : idx + 1] == b"l":
        items, pos = [], idx + 1
        while data[pos : pos + 1] != b"e":
            item, pos = decode_at(data, pos)
            items.append(item)
        return items, pos + 1
    ```
ref_files:
  - app/main.py
check:
  question: Why must a bencoded list decoder return both the decoded value AND the next byte offset?
  options:
    - Lists are always preceded by a fixed 4-byte length header
    - Lists can nest arbitrary lists, dicts, strings, and ints without knowing the end offset up
      front
    - Python cannot slice bytes objects recursively
  answer: 1
  explanation: Returning (value, next_index) lets recursive calls advance cleanly through nested
    containers in a single O(N) pass.
---

Bencoded lists can hold any mix of strings, integers, nested lists and dictionaries. Your
`decode_at(data, idx)` helper from the last stage pays off right here.

## Your task

Extend `decode` to handle bencoded lists:

- `l5:helloi52ee` → `["hello", 52]`
- `le` → `[]`
- `ll4:spami1eel3:egg4:hamse` → `[["spam", 1], ["egg", "hams"]]`

## What you need to know

A list starts with `l`, contains zero or more bencoded elements concatenated with no separator,
and ends with `e`. Because each element is self-delimiting, a recursive call tells you the exact
offset where the next element begins.

## Step by step

1. Add an `l` branch to `decode_at(data, idx)`.
2. Start `pos = idx + 1` and loop while `data[pos:pos+1] != b"e"`.
3. Call `item, pos = decode_at(data, pos)` and append `item` to `items`.
4. Return `(items, pos + 1)` to skip past the closing `e`.
5. Add a small `to_jsonable(value)` helper that recursively converts `bytes` to `str` inside
   lists (and later dicts) before passing the result to `json.dumps`.

## Common mistakes

- **Finding the closing `e` with `data.find(b"e")`** — fails immediately on `l5:helloi52ee`
  because the integer inside also ends with `e`.
- **Forgetting to guard against `pos >= len(data)`** — raise `ValueError` on truncated input.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 3
python tester.py 3
```

Use `python tester.py -v 3` if you want the full pytest assertion diff.
