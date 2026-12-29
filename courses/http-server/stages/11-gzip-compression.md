---
order: 11
id: gzip-compression
title: Gzip compression
difficulty: medium
extension: http-compression
estimate: 25
concepts:
  - gzip
  - binary data
  - Content-Length of compressed bodies
test: test_11_gzip.py
hints:
  - "`import gzip` then `gzip.compress(body_bytes)` returns the compressed bytes."
  - Compress first, then set `Content-Length` to the length of the **compressed** bytes.
  - |-
    ```python
    if "gzip" in encodings:
        body = gzip.compress(body)
        headers["Content-Encoding"] = "gzip"
    headers["Content-Length"] = str(len(body))
    ```
ref_files:
  - app/main.py
---

Time to actually shrink the bytes on the wire.

## Your task

When the client accepts gzip, compress the response body with gzip. `Content-Length` must be
the size of the compressed body.

The tester requests `/echo/<word>` with `Accept-Encoding: gzip`, decompresses your body and
compares it with `<word>`.

## What gzip is

gzip is a file format around the **DEFLATE** algorithm (LZ77 + Huffman coding). It finds
repeated byte sequences and replaces them with short references. Text with repetition, such as
HTML, JSON and logs, often shrinks by 70–90%.

Python ships it in the standard library:

```python
>>> import gzip
>>> data = b"hello " * 100
>>> len(data), len(gzip.compress(data))
(600, 32)
```

## Step by step

1. Build the body as before.
2. If gzip was negotiated, replace the body with `gzip.compress(body)`.
3. Compute `Content-Length` after compressing.

## Try it yourself

curl can decompress for you:

```bash
curl --compressed -v http://localhost:4221/echo/hello-hello-hello
curl -s -H "Accept-Encoding: gzip" http://localhost:4221/echo/abc | gunzip
```

## Run the tests

```bash
python tester.py
```

## Mentor notes

Compression costs CPU time. Production servers skip tiny responses, where the gzip header
alone would cost more than it saves, and skip formats that are already compressed, such as
JPEG and ZIP.

## Common mistakes

- **Computing `Content-Length` before compressing** — measure `len(compressed_bytes)`, not the length of the uncompressed string.
- **Double-encoding or adding trailing text** — write the raw bytes returned by `gzip.compress()` directly with no extra `\r\n`.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `gzip, binary data, Content-Length of compressed bodies`.
