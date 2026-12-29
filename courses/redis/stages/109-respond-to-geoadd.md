---
order: 109
id: respond-to-geoadd
title: Respond to GEOADD
difficulty: easy
extension: geospatial
estimate: 15
concepts:
  - GEOADD
  - API
test: test_109_respond_to_geoadd.py
hints:
  - Validate `(len(args) - 2) % 3 == 0`.
  - Parse `lon = float(args[i])`, `lat = float(args[i + 1])`, `member = args[i + 2]`.
ref_files:
  - app/geo.py
  - app/store.py
---

> **Extension:** `geospatial` — builds on the base server.

Parse `GEOADD <key> <lon> <lat> <member> [...]` and return the count of added members.

## What you need to know

Note Redis argument order: **longitude comes BEFORE latitude**! Support adding multiple `(lon, lat, member)` triples in one call.

## Wire format example

```text
GEOADD places 13.361389 38.115556 Palermo -> :1\r\n
```

## Step by step

1. Parse the command and arguments for **Respond to GEOADD** in `app/resp.py` and dispatch it to `app/geo.py` from `app/main.py`.
2. Validate longitude `[-180, 180]` and latitude `[-85.05112878, 85.05112878]` bounds before interleaving 52-bit geohash coordinates for sorted-set storage.
3. Update `app/geo.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 109`.
4. Confirm your implementation covers these test cases: `geoadd response`.
5. Run `python tester.py 109` to confirm every earlier base and `geospatial` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 109
```

## Common mistakes

- Swapping `(lat, lon)` instead of Redis's `(lon, lat)` order.
