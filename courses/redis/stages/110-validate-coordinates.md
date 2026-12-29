---
order: 110
id: validate-coordinates
title: Validate coordinates
difficulty: easy
extension: geospatial
estimate: 15
concepts:
  - WGS84
  - Web Mercator bounds
test: test_110_validate_coordinates.py
hints:
  - Check `-180 <= lon <= 180` and `-85.05112878 <= lat <= 85.05112878`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_110_validate_coordinates.py` and re-run `python tester.py --only 110 -v` to inspect
    any mismatch.
ref_files:
  - app/geo.py
  - app/store.py
---

> **Extension:** `geospatial` — builds on the base server.

Reject out-of-range coordinates with `-ERR invalid longitude,latitude pair <lon>,<lat>`.

## What you need to know

Redis uses Web Mercator projection bounds, so latitude is capped at `±85.05112878°` rather than `±90°`.

## Wire format example

```text
lon in [-180, 180], lat in [-85.05112878, 85.05112878]
```

## Step by step

1. Parse the command and arguments for **Validate coordinates** in `app/resp.py` and dispatch it to `app/geo.py` from `app/main.py`.
2. Validate longitude `[-180, 180]` and latitude `[-85.05112878, 85.05112878]` bounds before interleaving 52-bit geohash coordinates for sorted-set storage.
3. Update `app/geo.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 110`.
4. Confirm your implementation covers these test cases: `geoadd validate coords`.
5. Run `python tester.py 110` to confirm every earlier base and `geospatial` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 110
```

## Common mistakes

- Accepting latitude `90.0` (which falls outside Web Mercator bounds).
