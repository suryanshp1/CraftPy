---
order: 7
id: concurrent-requests
title: Concurrent requests
difficulty: hard
extension: concurrent-clients
estimate: 30
concepts:
- concurrency
- threads
- accept loop
- blocking I/O
test: test_07_concurrent_requests.py
hints:
- Put `server.accept()` inside a `while True:` loop.
- 'Spawn a daemon thread for each connection: `threading.Thread(target=handle_client, args=(conn,), daemon=True).start()`.'
ref_files:
- app/main.py
---

With a single thread, one idle client stuck in `recv()` blocks every other producer and
consumer in the cluster.

## Your task

Serve multiple clients concurrently by looping on `server.accept()` and dispatching each
connection to its own thread.

The tester opens 4 TCP connections first, then sends requests in **reverse order** (connection
4 first). A single-threaded broker will block waiting for connection 1 and time out.

## Step by step

1. Import `threading`.
2. In `main()`, loop forever:
   ```python
   while True:
       conn, _ = server.accept()
       threading.Thread(target=handle_client, args=(conn,), daemon=True).start()
   ```
3. Make sure your `handle_client` function owns all per-connection state locally so threads
   don't interfere with each other.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Calling `handle_client(conn)` instead of passing `target=handle_client`** — parentheses
  run it synchronously on the main thread before `Thread` even starts.
- **Forgetting `daemon=True`** — background threads can keep the process alive on shutdown.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 7
python tester.py 7
```
