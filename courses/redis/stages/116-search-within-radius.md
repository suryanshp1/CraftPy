---
order: 116
id: search-within-radius
title: Search within radius
difficulty: easy
extension: geospatial
estimate: 25
concepts:
  - GEOSEARCH
  - BYRADIUS
test: test_116_search_within_radius.py
hints:
  - Support `m`, `km`, `mi`, and `ft` units case-insensitively.
  - Return matching member names as an array of bulk strings.
ref_files:
  - app/geo.py
  - app/store.py
---

> **Extension:** `geospatial` — builds on the base server.

Implement `GEOSEARCH <key> FROMLONLAT <lon> <lat> BYRADIUS <r> <unit>` (and `FROMMEMBER`).

## What you need to know

Decode every member in the sorted set and return those whose Haversine distance is `<= radius_in_meters`.

## Wire format example

```text
GEOSEARCH places FROMLONLAT 15 37 BYRADIUS 100 km -> ["Catania"]
```

## Step by step

1. Parse the command and arguments for **Search within radius** in `app/resp.py` and dispatch it to `app/geo.py` from `app/main.py`.
2. Validate longitude `[-180, 180]` and latitude `[-85.05112878, 85.05112878]` bounds before interleaving 52-bit geohash coordinates for sorted-set storage.
3. Update `app/geo.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 116`.
4. Confirm your implementation covers these test cases: `geosearch byradius`.
5. Run `python tester.py 116` to confirm every earlier base and `geospatial` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 116
```

## Common mistakes

- Forgetting to convert `radius` from `km`/`mi`/`ft` to meters before comparing.
