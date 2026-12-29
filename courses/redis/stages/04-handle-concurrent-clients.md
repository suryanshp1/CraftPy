---
order: 4
id: handle-concurrent-clients
title: Handle concurrent clients
difficulty: medium
extension: base
estimate: 25
concepts:
  - concurrency
  - threading
  - accept loop
test: test_04_handle_concurrent_clients.py
hints:
  - Import `threading` and wrap `accept()` in `while True:`.
  - For each accepted `conn`, start `threading.Thread(target=handle_client, args=(conn,),
    daemon=True).start()`.
  - Use `threading.RLock()` around shared data structures before adding `SET`/`GET`.
ref_files:
  - app/main.py
  - app/resp.py
check:
  question: How do you signal a missing key (nil bulk string) in RESP2?
  options:
    - $0\r\n\r\n
    - $-1\r\n
    - +nil\r\n
  answer: 1
  explanation: "`$0\\r\\n\\r\\n` is an empty string, whereas `$-1\\r\\n` is a null bulk string (key
    does not exist)."
---

Accept and serve multiple TCP clients at the same time.

## What you need to know

If `handle_client()` runs on the main thread, client #2 stalls until client #1 disconnects. Spawn a daemon thread per accepted connection (or use an event loop) so the accept loop never blocks.

## Wire format example

```text
Client A & Client B connected simultaneously -> both receive +PONG\r\n
```

## Step by step

1. Implement **Handle concurrent clients** in `app/main.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Keep RESP2 wire framing byte-exact: distinguish missing keys (`$-1\r\n`) from empty strings (`$0\r\n\r\n`), and parse lengths on `bytes` before decoding UTF-8.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 4`.
4. Confirm your implementation covers these test cases: `concurrent clients`.
5. Run `python tester.py 4` to confirm every earlier base stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 4
```

## Common mistakes

- Calling `handle_client(conn)` directly inside the accept loop blocks all other clients.
- Forgetting `daemon=True` leaves hanging threads on shutdown.
