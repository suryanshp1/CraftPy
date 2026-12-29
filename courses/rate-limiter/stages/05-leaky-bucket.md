---
order: 5
id: leaky-bucket
title: Leaky bucket
difficulty: medium
extension: base
estimate: 25
concepts:
  - leaky bucket
  - traffic shaping
  - outflow rate
test: test_05_leaky_bucket.py
hints:
  - Track `(level, last_ts)` per key, starting **empty** at `(0.0, now)` when a key is first seen.
  - "Leak water lazily before checking admission: `level = max(0.0, level - max(0.0, now - last_ts)
    * rate)` and set `last_ts = now`."
  - Accept when `level + 1 <= capacity + 1e-9`, increasing `level` by `1` and printing `ALLOW
    <floor(capacity - level + 1e-9)>`. Otherwise reject with `DENY <(level + 1 - capacity) / rate>`.
ref_files:
  - app/main.py
check:
  question: How does a leaky bucket differ from a token bucket during a sudden burst of requests?
  options:
    - Token bucket lets bursts consume saved tokens up front; leaky bucket smooths outflow to a
      constant leak rate and rejects overflow
    - Leaky bucket uses O(N) timestamps per request
    - They behave identically on every input
  answer: 0
  explanation: Token buckets tolerate brief bursts up to capacity; leaky buckets enforce smooth pacing
    against downstream spikes.
---

Think of a bucket with a small hole drilled in the bottom. Requests pour water into the
top; water leaks out at a constant rate regardless of how fast traffic arrives. If the
bucket overflows, excess requests are rejected immediately. The **leaky bucket** is the
mirror image of the token bucket and is widely used when a downstream service demands a
predictable outflow rate.

## Your task

Add support for `leaky-bucket` to the `sim` subcommand:

```bash
python -m app.main sim leaky-bucket --capacity <C> --rate <R>
```

- `--capacity` is the maximum water level (new keys start **empty** at `level = 0.0`).
- `--rate` is the constant leak rate in requests per second.
- Before checking a request at timestamp `now`, drain `elapsed * rate` units (clamped so
  `level` never drops below `0.0`).
- If `level + 1 <= capacity` (within `EPS = 1e-9`), increment `level` by `1` and print
  `ALLOW <remaining_int>`, where `remaining_int = floor(capacity - level + EPS)`.
- Otherwise leave `level` untouched and print `DENY <retry_after_float_2dp>`, where
  `retry_after = (level + 1 - capacity) / rate`.

Example with `--capacity 3 --rate 1`:

| Input | Level after leak | Decision | Level after |
|---|---|---|---|
| `0.0 alice` | `0.0` | `ALLOW 2` | `1.0` |
| `0.0 alice` | `1.0` | `ALLOW 1` | `2.0` |
| `0.0 alice` | `2.0` | `ALLOW 0` | `3.0` |
| `0.0 alice` | `3.0` | `DENY 1.00` | `3.0` |
| `0.4 alice` | `2.6` | `DENY 0.60` | `2.6` |
| `1.0 alice` | `2.0` | `ALLOW 0` | `3.0` |

## What you need to know

Token bucket and leaky bucket are mathematically dual for single-bucket admission control:
replacing `tokens` with `capacity - level` and `refill` with `rate` turns one directly into
the other. Building both side by side makes the mental model concrete:

- **Token bucket** counts *available credit* (`capacity` down to `0`).
- **Leaky bucket** counts *queued water* (`0` up to `capacity`).

Just like the token bucket, draining lazily on arrival avoids background timers and keeps
per-key memory to two floats.

## Step by step

1. Create `LeakyBucketLimiter(capacity, rate)` storing `(level, last_ts)` per key.
2. Initialize unseen keys to `(0.0, now)`.
3. On each check, compute `elapsed = max(0.0, now - last_ts)`, set `level = max(0.0, level - elapsed * rate)`, and save `last_ts = now`.
4. If `level + 1 <= capacity + EPS`, add `1` to `level` and print `ALLOW <floor(capacity - level + EPS)>`.
5. Otherwise compute `overflow = level + 1 - capacity` and print `DENY <overflow / rate>`.

## Try it yourself

```bash
printf "0.0 alice\n0.0 alice\n0.0 alice\n0.0 alice\n0.4 alice\n1.0 alice\n10.0 alice\n" | \
  python -m app.main sim leaky-bucket --capacity 3 --rate 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Letting `level` go negative after a long idle gap** — always clamp with `max(0.0, ...)`, or a returning client earns free extra capacity beyond `capacity`.
- **Starting new keys at `level = capacity`** — that makes the bucket full from the start and blocks the very first request.
- **Forgetting to save `last_ts = now` on denied requests** — if you don't update `last_ts` after leaking, the next request will double-count the elapsed leak time.
