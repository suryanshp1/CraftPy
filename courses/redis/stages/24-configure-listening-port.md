---
order: 24
id: configure-listening-port
title: Configure listening port
difficulty: easy
extension: replication
estimate: 15
concepts:
  - --port
  - CLI config
test: test_24_configure_listening_port.py
hints:
  - Parse `--port` as `int` with default `6379`.
  - Bind to `("127.0.0.1", args.port)`.
ref_files:
  - app/replication.py
  - app/main.py
---

> **Extension:** `replication` — builds on the base server.

Support configuring the TCP listening port with `--port <port>` (default `6379`).

## What you need to know

Replication runs multiple Redis processes on the same host, so each instance needs its own port.

## Wire format example

```text
python -m app.main --port 6380
```

## Step by step

1. Implement **Configure listening port** in `app/replication.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Guard the replication byte odometer carefully: count exact raw wire bytes received from the master, and answer `REPLCONF GETACK *` *before* adding that `GETACK` frame.
3. Update `app/replication.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 24`.
4. Confirm your implementation covers these test cases: `configure listening port`.
5. Run `python tester.py 24` to confirm every earlier base and `replication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 24
```

## Common mistakes

- Keeping port `6379` hardcoded inside `serve_forever()`.
