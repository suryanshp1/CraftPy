---
order: 2
id: sliding-window-log
title: Sliding window log
difficulty: easy
extension: base
estimate: 20
concepts:
- sliding window log
- collections.deque
- boundary burst prevention
test: test_02_sliding_window_log.py
hints:
- Keep a `collections.deque` of accepted timestamps per key. Since input timestamps are ordered, the oldest timestamp is always at index `0`.
- Before deciding, pop from the left while `dq and now - dq[0] >= window - 1e-9`. Anything remaining falls inside the active window `(now - window, now]`.
- When the deque already holds `limit` entries, the next slot opens when `dq[0]` expires at `dq[0] + window`, so `retry_after = max(0.0, (dq[0] + window) - now)`.
ref_files:
- app/main.py
check:
  question: What is the main operational drawback of a sliding window log at high request rates?
  options:
  - It still permits a 2x burst across fixed boundaries
  - Memory grows linearly with the number of allowed requests per key in the window
  - It cannot compute an exact retry-after value
  answer: 1
  explanation: Every allowed request stores a timestamp in the key's deque, so high limits across millions of tenants require significant memory.
---

In Stage 1, a client could send `2` requests at `t = 9.5` and `2` more at `t = 10.0` —
passing every check while actually sending `4` requests inside a single second. The
**sliding window log** eliminates that boundary burst completely by tracking the exact
timestamp of every accepted request.

## Your task

Add support for `sliding-window-log` to the `sim` subcommand:

```bash
python -m app.main sim sliding-window-log --limit <N> --window <W>
```

Input lines on `stdin` stay `<timestamp_float> <key>`, and output stays:

- `ALLOW <remaining_int>` when fewer than `limit` prior accepted requests lie in `(now - window, now]`
- `DENY <retry_after_float_2dp>` otherwise, where `retry_after` is the exact time until the oldest active timestamp leaves the window

Example with `--limit 2 --window 10`:

| Input | Active log before | Output |
|---|---|---|
| `8.0 alice` | `[]` | `ALLOW 1` |
| `9.5 alice` | `[8.0]` | `ALLOW 0` |
| `10.0 alice` | `[8.0, 9.5]` | `DENY 8.00` |
| `18.0 alice` | `[9.5]` (`8.0` expired!) | `ALLOW 0` |

Notice how `t = 10.0` is denied even though a fixed window would have reset at `10.0`.

## What you need to know

A `collections.deque` gives O(1) appends on the right and O(1) expirations from the left.
Because the window is half-open `(now - window, now]`, a request at `t = 0.0` with
`window = 10` is **still active** at `t = 9.99` and **expired** at `t = 10.0`:

```python
while dq and now - dq[0] >= window - EPS:
    dq.popleft()
```

Crucially, **never append a denied timestamp** to the log. Recording rejected requests would
keep punishing a retrying client even when zero requests were actually served.

## Step by step

1. Add a `SlidingWindowLogLimiter` class with `_logs: dict[str, deque[float]]` (or `(ts, cost)` tuples to prepare for Stage 8).
2. On each check, retrieve or create the deque for `key`.
3. Pop all entries from the left whose age is `>= window - EPS`.
4. If the active count is below `limit`, append the current timestamp and return `ALLOW` with `limit - used`.
5. Otherwise compute `retry_after = max(0.0, (dq[0] + window) - now)` and return `DENY`.
6. Wire `"sliding-window-log"` into your CLI factory function.

## Try it yourself

```bash
printf "8.0 alice\n9.5 alice\n10.0 alice\n17.9 alice\n18.0 alice\n" | \
  python -m app.main sim sliding-window-log --limit 2 --window 10
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Appending denied timestamps to the log** — only accepted requests consume capacity.
- **Using strict `>` instead of `>=` when expiring entries** — at `now = 10.0`, an entry from `0.0` with `window = 10` must expire immediately so the request is allowed.
- **Scanning and copying a Python `list` with `pop(0)`** — that turns pruning into O(N) shifts; `collections.deque.popleft()` is O(1).
