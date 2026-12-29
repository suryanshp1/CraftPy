---
order: 3
id: parse-correlation-id
title: Parse Correlation ID
difficulty: medium
extension: base
estimate: 25
concepts:
  - request header
  - recv_exact
  - TCP stream framing
test: test_03_parse_correlation_id.py
hints:
  - Never assume a single `conn.recv(4096)` returns the whole frame. Write a small `recv_exact(conn,
    n)` loop.
  - The first 4 bytes are `message_size`. Inside the payload, `api_key` is bytes `[0:2]`,
    `api_version` is `[2:4]`, and `correlation_id` is `[4:8]`.
  - |-
    ```python
    size = struct.unpack(">i", recv_exact(conn, 4))[0]
    payload = recv_exact(conn, size)
    api_key, api_version, correlation_id = struct.unpack_from(">hhi", payload, 0)
    ```
ref_files:
  - app/main.py
check:
  question: At what byte offset inside every Kafka request frame does the 4-byte `correlation_id` begin?
  options:
    - Offset 0
    - Offset 4 (after message_size)
    - Offset 8 (after api_key + api_version)
  answer: 2
  explanation: "Layout: bytes 0–3 `message_size`, 4–5 `api_key`, 6–7 `api_version`, 8–11
    `correlation_id` (big-endian int32)."
---

Real Kafka clients pipeline multiple requests and match every response back to its original
request using `correlation_id`. Hardcoding `7` won't work for long.

## Your task

Read the incoming Kafka request frame from the client, parse `correlation_id` from the
request header, and echo that exact `correlation_id` back in your response header.

## Kafka Request Header (first 8 bytes)

```
Offset  Size  Type   Field
0       4     INT32  message_size        (frame prefix)
---- payload starts here ----
0       2     INT16  request_api_key     (e.g. 18 = ApiVersions)
2       2     INT16  request_api_version (e.g. 4)
4       4     INT32  correlation_id      (client-chosen ID to echo back)
```

Notice the `struct` format string `">hhi"`:
- `>` = big-endian
- `h` = signed 16-bit integer (`INT16`)
- `i` = signed 32-bit integer (`INT32`)

## Step by step

1. Write a helper `recv_exact(conn, n)` that loops calling `conn.recv(n - len(buf))` until
   exactly `n` bytes are collected (returning `None` on EOF).
2. Read the 4-byte `message_size`.
3. Read exactly `message_size` bytes into `payload`.
4. Unpack `api_key, api_version, correlation_id = struct.unpack_from(">hhi", payload, 0)`.
5. Reply with `struct.pack(">ii", 4, correlation_id)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Skipping the `message_size` prefix** — reading `correlation_id` at byte 4 instead of
  byte 8 of the stream gives you `api_key` and `api_version` instead.
- **Calling `conn.recv(size)` once** — TCP is a byte stream and may split frames across reads.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 3
python tester.py 3
```
