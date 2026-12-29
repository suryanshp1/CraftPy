---
order: 112
id: calculate-location-score
title: Calculate location score
difficulty: hard
extension: geospatial
estimate: 35
concepts:
  - 52-bit geohash
  - bit interleaving
test: test_112_calculate_location_score.py
hints:
  - Use `STEP = 1 << 26`, `MIN_LAT = -85.05112878`, `MAX_LAT = 85.05112878`, `MIN_LON = -180.0`,
    `MAX_LON = 180.0`.
  - Check Palermo gives `3479099956230698` and Catania gives `3479447370796909`.
ref_files:
  - app/geo.py
  - app/store.py
---

> **Extension:** `geospatial` — builds on the base server.

Compute Redis's exact 52-bit interleaved integer geohash score for `(lon, lat)`.

## What you need to know

Normalize `lat` and `lon` into `[0, 2^26)`, truncate to 26-bit ints, then interleave bits (`lat` in even positions, `lon` in odd positions) to produce a 52-bit integer stored as the zset float score.

## Wire format example

```text
Palermo (13.361389, 38.115556) -> score 3479099956230698
```

## Step by step

1. Parse the command and arguments for **Calculate location score** in `app/resp.py` and dispatch it to `app/geo.py` from `app/main.py`.
2. Validate longitude `[-180, 180]` and latitude `[-85.05112878, 85.05112878]` bounds before interleaving 52-bit geohash coordinates for sorted-set storage.
3. Update `app/geo.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 112`.
4. Confirm your implementation covers these test cases: `geo calculate score`.
5. Run `python tester.py 112` to confirm every earlier base and `geospatial` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 112
```

## Common mistakes

- Swapping even/odd bit positions puts longitude and latitude backwards.
