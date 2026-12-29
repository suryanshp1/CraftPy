---
order: 13
id: concurrent-persistent-connections
title: Concurrent persistent connections
difficulty: medium
extension: http-persistent-connections
estimate: 15
concepts:
  - threads
  - connection lifetime
test: test_13_concurrent_persistent.py
hints:
  - If each connection already has its own thread *and* its own loop, this stage should pass without
    changes.
  - Make sure no state is shared between connections — the leftover buffer must be a local variable
    inside `handle_client`, not a global.
ref_files:
  - app/main.py
---

Persistent connections and concurrency have to work together: several clients, each keeping
its connection open and sending more than one request.

## Your task

Handle several persistent connections at the same time. The tester opens three connections and
sends requests on them in turns: connection 1, 2, 3, then 1, 2, 3 again.

## What can go wrong

- **Shared buffers.** A global `buffer` variable would mix bytes from different clients.
- **Handling connections one by one.** If your accept loop serves one connection fully before
  accepting the next, connection 2 waits until connection 1 closes.

With one thread per connection and all per-connection state inside the thread's function, both
problems disappear.

## Run the tests

```bash
python tester.py
```

## Mentor notes

Thread-per-connection works well up to a few thousand clients. Beyond that, memory per thread
and context switching become a problem. Event loops (`selectors`, `asyncio`) solve that, which
is why nginx and Node.js use them.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `4221`):

```bash
python tester.py --only 13
python tester.py 13
```

## Common mistakes

- **Breaking out of the loop after one response** — keep reading subsequent HTTP requests from the same socket until EOF (`b""`) or `Connection: close`.
- **Sharing mutable request buffers across threads** — keep per-connection read buffers local to each client handler.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `threads, connection lifetime`.
