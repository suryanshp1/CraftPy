---
order: 2
id: send-correlation-id
title: Send Correlation ID
difficulty: easy
extension: base
estimate: 20
concepts:
- binary framing
- big-endian
- message_size
- correlation_id
test: test_02_send_correlation_id.py
hints:
- All Kafka wire integers are big-endian (network byte order). Use `struct.pack('>ii', message_size, correlation_id)`.
- '`message_size` is the byte count of everything *after* the 4-byte `message_size` prefix itself — here,
  `4`.'
- '```python

  response = struct.pack(">ii", 4, 7)

  conn.sendall(response)

  ```'
ref_files:
- app/main.py
check:
  question: Why does Kafka echo back the client's `correlation_id`?
  options:
  - To encrypt the payload
  - So the client can match each response to the in-flight request that triggered it
  - To identify the broker's disk volume
  answer: 1
  explanation: Because clients pipeline multiple requests on one TCP socket, `correlation_id` correlates
    each reply back to its original call.
---

HTTP separates messages with text lines and `\r\n\r\n`. Kafka uses **length-prefixed binary
framing** in **big-endian** (network byte order): every request and every response begins with
a 4-byte signed integer `message_size`, followed by exactly `message_size` bytes.

## Your task

After accepting a TCP connection on port `9092`, send back a minimal Kafka response frame
with:

- `message_size` (`INT32`, big-endian): `4`
- `correlation_id` (`INT32`, big-endian): `7`

## Wire layout

```
Offset  Size  Field           Value
0       4     message_size    0x00 0x00 0x00 0x04  (4 bytes follow)
4       4     correlation_id  0x00 0x00 0x00 0x07  (7)
```

Why big-endian? TCP transports raw bytes with no notion of integer endianness. Different CPU
architectures store multi-byte integers differently in memory, so network protocols fix a
standard order: most-significant byte first (`>` in Python's `struct` module).

## Step by step

1. Import `struct`.
2. Accept a connection: `conn, _ = server.accept()`.
3. Pack `message_size = 4` and `correlation_id = 7` with `struct.pack(">ii", 4, 7)`.
4. Send it with `conn.sendall(...)` inside a `with conn:` block.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using little-endian (`<ii`) or native order (`ii`)** — always use `>` for big-endian.
- **Including `message_size` inside `message_size`** — `8` is wrong here; only the 4-byte
  `correlation_id` follows the prefix.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 2
python tester.py 2
```
