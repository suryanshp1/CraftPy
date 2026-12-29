---
order: 10
id: multiple-compression-schemes
title: Multiple compression schemes
difficulty: medium
extension: http-compression
estimate: 20
concepts:
  - comma-separated header values
  - list parsing
test: test_10_multiple_schemes.py
hints:
  - '`[e.strip() for e in value.split(",")]` turns `"invalid-1, gzip, invalid-2"` into
    `["invalid-1", "gzip", "invalid-2"]`.'
  - Check `"gzip" in encodings` instead of comparing the whole header to `"gzip"`.
ref_files:
  - app/main.py
---

Real clients rarely send a single encoding. Browsers usually send something like
`Accept-Encoding: gzip, deflate, br, zstd`.

## Your task

Handle a comma-separated list in `Accept-Encoding`:

- `Accept-Encoding: invalid-1, gzip, invalid-2` → respond with `Content-Encoding: gzip`
- `Accept-Encoding: invalid-1, invalid-2` → no `Content-Encoding` header

## List-valued headers

Many HTTP headers hold comma-separated lists: `Accept`, `Accept-Encoding`, `Cache-Control`,
`Connection`. Values can have spaces after the commas, and some carry weights such as
`gzip;q=0.8`. You don't need weights for the tests, but think about how you'd handle them.

## Step by step

1. Split the header value on commas and strip whitespace from each item.
2. Pick `gzip` if it's in the list.

## Run the tests

```bash
python tester.py
```

## Going further

Parse quality values: in `Accept-Encoding: gzip;q=0, deflate` the client says gzip is *not*
acceptable. Supporting `q=0` correctly is a nice extra challenge.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `4221`):

```bash
python tester.py --only 10
python tester.py 10
```

## Common mistakes

- **Checking exact equality `header == "gzip"`** — clients send comma-separated lists like `deflate, gzip, br`; split on `,` and trim spaces.
- **Crashing when `Accept-Encoding` is absent** — default to empty list and send an uncompressed response cleanly.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `comma-separated header values, list parsing`.
