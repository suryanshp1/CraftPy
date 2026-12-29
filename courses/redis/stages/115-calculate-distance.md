---
order: 115
id: calculate-distance
title: Calculate distance
difficulty: medium
extension: geospatial
estimate: 25
concepts:
  - Haversine
  - GEODIST
test: test_115_calculate_distance.py
hints:
  - Decode both members' geohash scores before computing Haversine distance.
  - Format the result as `f"{d:.4f}"`.
ref_files:
  - app/geo.py
  - app/store.py
---

> **Extension:** `geospatial` — builds on the base server.

Implement `GEODIST <key> <m1> <m2> [m|km|mi|ft]` using the Haversine formula.

## What you need to know

Redis uses Earth radius `R = 6372797.560856` meters and converts with `m=1`, `km=1000`, `mi=1609.34`, `ft=0.3048`. Return `$-1\r\n` if either member is missing.

## Wire format example

```text
GEODIST places Palermo Catania km -> "166.2742"
```

## Step by step

1. Parse the command and arguments for **Calculate distance** in `app/resp.py` and dispatch it to `app/geo.py` from `app/main.py`.
2. Validate longitude `[-180, 180]` and latitude `[-85.05112878, 85.05112878]` bounds before interleaving 52-bit geohash coordinates for sorted-set storage.
3. Update `app/geo.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 115`.
4. Confirm your implementation covers these test cases: `geodist`.
5. Run `python tester.py 115` to confirm every earlier base and `geospatial` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 115
```

## Common mistakes

- Using mean radius `6371000` causes slight drift compared to Redis's `6372797.560856`.
