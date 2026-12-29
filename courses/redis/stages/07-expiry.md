---
order: 7
id: expiry
title: Expiry
difficulty: medium
extension: base
estimate: 25
concepts:
  - TTL
  - expiry
  - passive eviction
test: test_07_expiry.py
hints:
  - Parse optional `PX <ms>` and `EX <s>` arguments case-insensitively after `SET key value`.
  - Store `(value, expiry_ms)` where `expiry_ms` is `None` for persistent keys.
  - In `get_entry()`, delete the key if `time.time() * 1000.0 >= expiry_ms`.
ref_files:
  - app/main.py
  - app/resp.py
check:
  question: Why store expiry timestamps as an absolute epoch deadline (e.g., `time.monotonic() + ttl`)
    rather than decrementing counters?
  options:
    - Absolute deadlines allow O(1) lazy expiration on read with zero background tick drift
    - Python integers cannot decrement
    - Clients always pass wall-clock timestamps to `PX`
  answer: 0
  explanation: Comparing `now >= deadline` on access handles both `EX` and `PX` cleanly without per-key timers.
---

Support millisecond (`PX`) and second (`EX`) expiry options on `SET`.

## What you need to know

Store an optional absolute expiry timestamp in milliseconds alongside each value (`time.time() * 1000.0 + ttl_ms`). Using wall-clock epoch milliseconds makes later RDB expiry timestamps (`0xFC`/`0xFD`) plug straight into the exact same field. Lazily delete expired keys on read.

## Wire format example

```text
SET foo bar PX 120 -> +OK\r\n
(after 200ms) GET foo -> $-1\r\n
```

## Step by step

1. Parse the command and arguments for **Expiry** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Keep RESP2 wire framing byte-exact: distinguish missing keys (`$-1\r\n`) from empty strings (`$0\r\n\r\n`), and parse lengths on `bytes` before decoding UTF-8.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 7`.
4. Confirm your implementation covers these test cases: `set with expiry`.
5. Run `python tester.py 7` to confirm every earlier base stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 7
```

## Common mistakes

- Using `<` instead of `>=` delays expiry by a tick.
- Forgetting to overwrite `expiry_ms` to `None` when a later `SET` omits `PX`/`EX`.
