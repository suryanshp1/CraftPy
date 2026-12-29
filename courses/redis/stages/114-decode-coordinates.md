---
order: 114
id: decode-coordinates
title: Decode coordinates
difficulty: hard
extension: geospatial
estimate: 30
concepts:
  - geohash decode
  - midpoint
test: test_114_decode_coordinates.py
hints:
  - Average `grid_min` and `grid_max` to minimize worst-case quantization error.
  - Format coordinates as bulk strings.
ref_files:
  - app/geo.py
  - app/store.py
---

> **Extension:** `geospatial` — builds on the base server.

De-interleave the 52-bit geohash integer back into `(lon, lat)` cell midpoints.

## What you need to know

Compact even bits to recover `lat_int` and odd bits (`code >> 1`) to recover `lon_int`, then take the center of each grid cell `[int/STEP, (int+1)/STEP]`.

## Wire format example

```text
decode(3479099956230698) -> (13.361389..., 38.115556...)
```

## Step by step

1. Parse the command and arguments for **Decode coordinates** in `app/resp.py` and dispatch it to `app/geo.py` from `app/main.py`.
2. Validate longitude `[-180, 180]` and latitude `[-85.05112878, 85.05112878]` bounds before interleaving 52-bit geohash coordinates for sorted-set storage.
3. Update `app/geo.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 114`.
4. Confirm your implementation covers these test cases: `geopos decode coordinates`.
5. Run `python tester.py 114` to confirm every earlier base and `geospatial` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 114
```

## Common mistakes

- Returning the cell corner instead of midpoint doubles maximum error.
