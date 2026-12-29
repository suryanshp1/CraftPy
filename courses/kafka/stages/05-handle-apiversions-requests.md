---
order: 5
id: handle-apiversions-requests
title: Handle ApiVersions requests
difficulty: hard
extension: base
estimate: 40
concepts:
  - ApiVersions
  - COMPACT_ARRAY
  - UNSIGNED_VARINT
  - TAG_BUFFER
test: test_05_handle_apiversions_requests.py
hints:
  - A Kafka `COMPACT_ARRAY` encodes its length as `UNSIGNED_VARINT(len(items) + 1)`. An empty array
    is `0x01`; one element is `0x02`.
  - An empty `TAG_BUFFER` is a single zero byte (`0x00`).
  - >-
    ApiVersions v4 response body (after `correlation_id`):

    - `error_code`: `INT16`

    - `api_keys`: `COMPACT_ARRAY` of `{ api_key: INT16, min_version: INT16, max_version: INT16,
    TAG_BUFFER }`

    - `throttle_time_ms`: `INT32` (`0`)

    - `TAG_BUFFER` (`0x00`)
ref_files:
  - app/main.py
check:
  question: Why does `ApiVersions` use Response Header **v0** (no trailing `TAG_BUFFER`) even for request v4?
  options:
    - Clients calling `ApiVersions` may be too old to know whether flexible headers are supported yet
    - TCP strips trailing zero bytes automatically
    - Response Header v1 forbids correlation IDs
  answer: 0
  explanation: Header v0 keeps `ApiVersions` universally decodable during the initial
    capability-negotiation handshake.
---

The first RPC any Kafka client sends after connecting is **`ApiVersions` (API key `18`)**. It
asks the broker: *"Which APIs do you support, and which versions of each?"*

## Your task

Return a complete **ApiVersions v4** response advertising at least API key `18`
(`ApiVersions`) with `min_version = 0` and `max_version >= 4`.

## Response format (Header v0 + Body v4)

```
Field                 Type            Notes
message_size          INT32           length of everything below
correlation_id        INT32           Response Header v0 (NO tag buffer!)
error_code            INT16           0 if 0 <= api_version <= 4 else 35
api_keys              COMPACT_ARRAY   uvarint(count + 1), then each entry:
  .api_key            INT16           18 for ApiVersions
  .min_version        INT16           0
  .max_version        INT16           4
  .tag_buffer         TAG_BUFFER      0x00
throttle_time_ms      INT32           0
tag_buffer            TAG_BUFFER      0x00
```

## What is a `COMPACT_ARRAY`?

In KIP-482 flexible versions, arrays save bytes by using an `UNSIGNED_VARINT` equal to
`length + 1`:
- `0` means `null`
- `1` means empty array `[]`
- `N + 1` means an array of `N` elements

## Step by step

1. Write an `encode_uvarint(value)` helper (base-128 LEB128).
2. Write `encode_compact_array_len(n)` returning `encode_uvarint(n + 1)`.
3. Keep a list `SUPPORTED_APIS = [(18, 0, 4)]` so adding new APIs in later stages is a one-line
   change.
4. Pack `correlation_id`, `error_code`, compact array of API entries (each followed by `0x00`),
   `throttle_time_ms = 0`, and trailing `0x00`.
5. Frame with `struct.pack(">i", len(body)) + body`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Adding a `TAG_BUFFER` right after `correlation_id`** — ApiVersions uniquely uses
  Response Header v0 with *no* header tag buffer.
- **Encoding array length as `len(apis)` instead of `len(apis) + 1`** — causes the parser to
  see `count - 1` items.
- **Forgetting per-element `TAG_BUFFER` bytes** — every struct in a flexible version ends with
  its own `0x00` tag buffer.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 5
python tester.py 5
```
