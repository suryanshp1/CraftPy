---
order: 6
id: concurrent-connections
title: Concurrent connections
difficulty: easy
extension: base
estimate: 30
concepts:
  - threads
  - blocking I/O
  - concurrency
test: test_06_concurrent.py
hints:
  - Move everything you do with one `connection` into a function such as `handle_client(connection)`.
  - "Start a new thread per connection: `threading.Thread(target=handle_client, args=(connection,),
    daemon=True).start()`."
  - |-
    ```python
    import threading

    def handle_client(connection):
        with connection:
            data = connection.recv(4096)
            ...  # parse, route, sendall

    while True:
        connection, _ = server_socket.accept()
        threading.Thread(target=handle_client, args=(connection,), daemon=True).start()
    ```
ref_files:
  - app/main.py
check:
  question: Why does a single-threaded `accept()` loop stall when one client opens a socket and sends
    nothing?
  options:
    - Python closes idle sockets after 10 ms
    - The loop blocks on that client’s `recv()` instead of returning to `accept()` new clients
    - TCP only allows one connection per machine
  answer: 1
  explanation: Spawning a thread per connection (or using an event loop) isolates slow clients so
    others are served immediately.
---

Right now your server handles one client at a time. While it waits for one slow client, every
other client waits too. Real servers handle many clients at once.

## Your task

Serve multiple clients at the same time.

The tester opens four connections, **then** sends requests on them in reverse order (the last
connection first). A one-at-a-time server is stuck waiting for data on the first connection and
never reaches the others.

## Why your server blocks

`accept()` and `recv()` are **blocking** calls: your program sits on that line until something
happens. With one loop and no threads:

```
accept client 1 → recv from client 1 (waits…)  ← client 2, 3, 4 are ignored
```

There are three classic fixes:

| Approach | How | Used by |
|---|---|---|
| Threads | one thread per connection | Apache (prefork/worker), many Java servers |
| Processes | one process per connection | old CGI servers |
| Event loop | one thread watches many sockets (`select`, `asyncio`) | nginx, Node.js, Uvicorn |

Threads are the simplest to write, so start there. Python threads are a good fit for network
servers because a thread waiting on the network releases the GIL.

## Step by step

1. Move all per-connection code into `handle_client(connection)`.
2. In the accept loop, start a thread for each new connection.
3. Pass `daemon=True` so the threads don't keep your program alive when you press `Ctrl+C`.

## Try it yourself

Open a raw connection with `nc` (netcat) and type nothing. While it's open, use curl in a
third terminal — it should still get an answer.

```bash
nc localhost 4221               # terminal 2: leave it open
curl -i http://localhost:4221/  # terminal 3
```

## Run the tests

```bash
python tester.py
```

## Going further

Once everything passes, try rewriting the server with `asyncio.start_server`. Same behaviour,
no threads — that's how modern Python web servers work.

## Common mistakes

- **Calling `handle_client(conn)` synchronously** — one idle socket blocks `accept()` for every other client.
- **Forgetting `daemon=True` or socket cleanup** — wrap per-connection work in `with conn:` so file descriptors never leak on errors.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `threads, blocking I/O, concurrency`.
