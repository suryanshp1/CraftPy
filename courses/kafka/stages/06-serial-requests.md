---
order: 6
id: serial-requests
title: Serial requests
difficulty: medium
extension: concurrent-clients
estimate: 20
concepts:
- persistent connections
- request loop
- EOF
test: test_06_serial_requests.py
hints:
- Wrap your read-parse-respond logic in a `while True:` loop.
- When `recv_exact(conn, 4)` returns `None`, the client closed the connection — `break` or `return` cleanly.
ref_files:
- app/main.py
---

Kafka clients don't open a new TCP connection for every RPC. They open **one long-lived
connection** and send many requests one after another over it: `ApiVersions`, then
`DescribeTopicPartitions`, then dozens of `Produce` or `Fetch` requests.

## Your task

Keep reading and answering requests in a loop on the same TCP connection until the client
closes it.

The tester opens a single connection and sends 5 sequential `ApiVersions` requests with
different random correlation IDs.

## Step by step

1. Move your per-connection logic into a function `handle_client(conn)`.
2. Inside `with conn:`, loop with `while True:`.
3. Call `size_bytes = recv_exact(conn, 4)`. If `size_bytes is None`, return.
4. Read `message_size` bytes, parse, build the response, and `conn.sendall(resp)`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Closing `conn` inside the loop** — put `with conn:` *outside* `while True:`.
- **Crashing on EOF** — when the client disconnects, `recv()` returns `b""`; handle that by
  exiting the loop cleanly instead of calling `struct.unpack` on empty bytes.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 6
python tester.py 6
```
