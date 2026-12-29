---
order: 111
id: store-a-location
title: Store a location
difficulty: medium
extension: geospatial
estimate: 15
concepts:
  - sorted set backing
  - GEOADD
test: test_111_store_a_location.py
hints:
  - Delegate storage directly to `self.store.zadd(key, pairs)`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_111_store_a_location.py`
    and re-run `python tester.py --only 111 -v` to inspect any mismatch.
ref_files:
  - app/geo.py
  - app/store.py
---

> **Extension:** `geospatial` — builds on the base server.

Store geospatial locations inside a regular sorted set so `TYPE`, `ZRANGE`, and `ZSCORE` work on geo keys.

## What you need to know

This mirrors real Redis: there is no separate geo data type on the wire or in memory.

## Wire format example

```text
TYPE places -> +zset\r\n
```

## Step by step

1. Parse the command and arguments for **Store a location** in `app/resp.py` and dispatch it to `app/geo.py` from `app/main.py`.
2. Validate longitude `[-180, 180]` and latitude `[-85.05112878, 85.05112878]` bounds before interleaving 52-bit geohash coordinates for sorted-set storage.
3. Update `app/geo.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 111`.
4. Confirm your implementation covers these test cases: `geo store location`.
5. Run `python tester.py 111` to confirm every earlier base and `geospatial` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 111
```

## Common mistakes

- Using a separate dictionary breaks `TYPE`, `ZRANGE`, and `ZSCORE`.
