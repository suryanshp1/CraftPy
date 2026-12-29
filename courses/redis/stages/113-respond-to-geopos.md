---
order: 113
id: respond-to-geopos
title: Respond to GEOPOS
difficulty: easy
extension: geospatial
estimate: 15
concepts:
  - GEOPOS
  - null arrays
test: test_113_respond_to_geopos.py
hints:
  - Return a list with one entry per requested member argument.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_113_respond_to_geopos.py` and re-run `python tester.py --only 113 -v` to inspect any
    mismatch.
ref_files:
  - app/geo.py
  - app/store.py
---

> **Extension:** `geospatial` — builds on the base server.

Implement `GEOPOS <key> <member> [...]` returning coordinates or null array `*-1\r\n` for missing members.

## What you need to know

For each requested member, return `[lon_str, lat_str]` if present, or `*-1\r\n` if missing.

## Wire format example

```text
GEOPOS places Palermo NonExisting -> [[lon, lat], *-1\r\n]
```

## Step by step

1. Parse the command and arguments for **Respond to GEOPOS** in `app/resp.py` and dispatch it to `app/geo.py` from `app/main.py`.
2. Validate longitude `[-180, 180]` and latitude `[-85.05112878, 85.05112878]` bounds before interleaving 52-bit geohash coordinates for sorted-set storage.
3. Update `app/geo.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 113`.
4. Confirm your implementation covers these test cases: `geopos response`.
5. Run `python tester.py 113` to confirm every earlier base and `geospatial` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 113
```

## Common mistakes

- Skipping missing members instead of emitting `*-1\r\n` placeholders.
