---
order: 2
id: decode-bencoded-integers
title: Decode bencoded integers
difficulty: easy
extension: base
estimate: 15
concepts:
  - bencode
  - integers
  - parsing
test: test_02_decode_integers.py
hints:
  - "Check the first byte: if it is `b'i'`, find the matching `b'e'` with `data.find(b'e', idx +
    1)`."
  - Reject invalid encodings like `i-0e` or leading zeros like `i03e` so your decoder stays
    spec-compliant.
  - |-
    ```python
    if data[idx : idx + 1] == b"i":
        end = data.index(b"e", idx + 1)
        return int(data[idx + 1 : end]), end + 1
    ```
ref_files:
  - app/main.py
check:
  question: Which bencoded integer is invalid according to the BitTorrent specification?
  options:
    - i0e
    - i-42e
    - i03e
  answer: 2
  explanation: Leading zeros (like i03e) and negative zero (i-0e) are forbidden so every integer has
    exactly one canonical encoding.
---

Next up in bencode: **integers**. A single `.torrent` file uses integers for file length,
piece length, tracker intervals and peer counts.

## Your task

Extend `python -m app.main decode <value>` to decode bencoded integers and print them as JSON:

- `i52e` → `52`
- `i-52e` → `-52`
- `i0e` → `0`
- `i4294967296e` → `4294967296`

## What you need to know

A bencoded integer starts with `i`, ends with `e`, and contains a base-10 integer in between:

- Positive and negative numbers are allowed (`i42e`, `i-42e`).
- Zero is `i0e`.
- Leading zeros (`i03e`, `i-03e`) and negative zero (`i-0e`) are invalid per BEP-3.
- There is no fixed 32-bit limit; Python's arbitrary-precision `int` handles large file sizes
  automatically.

## Step by step

1. Refactor your decoder into a helper `decode_at(data: bytes, idx: int) -> tuple[value, next_idx]`.
   Returning the next unread index makes lists and dictionaries trivial in the next two stages.
2. When `data[idx:idx+1]` is `b"i"`, find the closing `b"e"` starting at `idx + 1`.
3. Parse the digits between `idx + 1` and `end` as `int`, and return `(value, end + 1)`.
4. When `data[idx:idx+1]` is a digit, keep your string-decoding branch and return `(bytes_val, end)`.
5. Print `json.dumps(val.decode() if isinstance(val, bytes) else val)`.

## Common mistakes

- **Using `data[idx] == "i"`** — indexing a `bytes` object in Python returns an `int`, not a
  one-byte `bytes` object. Slice `data[idx:idx+1]` or compare against `ord("i")`.
- **Wrapping `json.dumps` with `str(...)`** — JSON integers must be unquoted (`52`, not `"52"`).

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 2
python tester.py 2
```

Use `python tester.py -v 2` if you want the full pytest assertion diff.
