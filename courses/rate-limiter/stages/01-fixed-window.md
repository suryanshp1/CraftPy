---
order: 1
id: fixed-window
title: Fixed window counter
difficulty: very_easy
extension: base
estimate: 20
concepts:
  - fixed window bucketing
  - floor division
  - retry-after math
test: test_01_fixed_window.py
hints:
  - Compute the integer bucket index with `win_id = math.floor(now / window)`. Every timestamp
    inside `[k * window, (k + 1) * window)` maps to bucket `k`.
  - Store `(win_id, count)` per key. When `win_id` changes from what is stored for that key, reset
    `count` to `0` before checking `count + 1 <= limit`.
  - On denial, the bucket resets at `(win_id + 1) * window`, so `retry_after = max(0.0, (win_id + 1)
    * window - now)`. Format with `f"DENY {retry_after:.2f}"`.
ref_files:
  - app/main.py
check:
  question: What is the classic flaw of a fixed window counter?
  options:
    - It cannot store counts for more than one client
    - A client can send up to 2x the limit across a window boundary
    - It uses O(N) memory per request inside a window
  answer: 1
  explanation: Sending `limit` requests just before a boundary and another `limit` requests right
    after it passes every fixed-window check while doubling the real burst rate.
---

The simplest way to cap request volume is to slice time into equal-width buckets — say,
10-second windows — and count how many requests each client sends in the current bucket.
Even with its well-known boundary-burst flaw, the fixed window counter is fast, uses O(1)
memory per key, and establishes the deterministic simulator harness you will reuse across
the next five stages.

## Your task

Implement the `sim` subcommand for `fixed-window`:

```bash
python -m app.main sim fixed-window --limit <N> --window <W>
```

Read request lines from `stdin`, ignoring blank or whitespace-only lines. Each non-empty
line has the format:

```text
<timestamp_float> <key>
```

For each request line, emit exactly one line on `stdout`:

- If allowed: `ALLOW <remaining_int>` (how many more requests fit in the current window)
- If denied: `DENY <retry_after_float_2dp>` (seconds until the current window ends, rounded to 2 decimal places)

Example with `--limit 3 --window 10`:

| Input | Output | Why |
|---|---|---|
| `0.0 alice` | `ALLOW 2` | bucket 0, count 1 of 3 |
| `1.5 alice` | `ALLOW 1` | bucket 0, count 2 of 3 |
| `2.0 alice` | `ALLOW 0` | bucket 0, count 3 of 3 |
| `2.5 alice` | `DENY 7.50` | bucket 0 ends at `10.0`, so `10.0 - 2.5 = 7.50` |
| `10.0 alice` | `ALLOW 2` | bucket 1 begins fresh |

## What you need to know

Floor division maps any timestamp cleanly to its window index:

- `window_id = math.floor(now / window)`
- `window_end = (window_id + 1) * window`

When a request arrives for a key whose stored `window_id` differs from the current one, you
simply replace its entry with `(window_id, 0)` — no background timer thread is needed.
Floating-point arithmetic can leave tiny errors like `1.0 - 1e-12`, so adding a small
epsilon (`EPS = 1e-9`) when comparing counts avoids phantom rejections.


## Boundary-burst flaw (limit = 4, window = 10s)

```text
Window 0 [0s..10s)       │ Window 1 [10s..20s)
             x x x x     │ x x x x
             8  9 9.5 9.9│ 10.1 10.2 10.4 10.6   ──► 8 requests allowed in ~2.6s!
```

## Step by step

1. Parse `sim`, the algorithm name, `--limit` (int), and `--window` (float) using `argparse`.
2. Build a `FixedWindowLimiter` holding a dict mapping `key -> (win_id, count)`.
3. For each non-blank line on `stdin`, split into `ts = float(parts[0])` and `key = parts[1]`.
4. Compute `win_id = math.floor(ts / window)`. Reset `count = 0` when the stored bucket does not match.
5. If `count + 1 <= limit`, increment `count`, save `(win_id, count)`, and print `ALLOW <limit - count>`.
6. Otherwise print `DENY <window_end - ts>` formatted to two decimal places.

## Try it yourself

```bash
printf "8.0 alice\n9.9 alice\n9.95 alice\n10.0 alice\n" | \
  python -m app.main sim fixed-window --limit 2 --window 10
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `int(ts // window)` carelessly with floats** — prefer `math.floor(ts / window)` so negative or exact boundary timestamps stay consistent.
- **Formatting `retry_after` with default float printing** — `DENY 1.0` fails the contract; always print two decimal places (`DENY 1.00`).
- **Incrementing `count` on denied requests** — rejected requests must never consume quota or push counts past `limit`.
