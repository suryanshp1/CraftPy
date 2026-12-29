---
order: 3
id: sliding-window-counter
title: Sliding window counter
difficulty: medium
extension: base
estimate: 25
concepts:
  - sliding window counter
  - weighted interpolation
  - O(1) memory trade-off
test: test_03_sliding_window_counter.py
hints:
  - Track `(curr_id, curr_count, prev_id, prev_count)` per key. When `win_id == curr_id + 1`, rotate
    current into previous; when `win_id > curr_id + 1`, zero both because an entire window passed
    with no traffic.
  - Compute `elapsed = now - win_id * window` and `weight = max(0.0, 1.0 - elapsed / window)`. The
    estimate is `prev_count * weight + curr_count` (only when `prev_id == win_id - 1`).
  - On denial, solve `effective_prev * (1 - (elapsed + dt) / window) + curr_count + 1 <= limit` for
    `dt`, clamped to `[0, window - elapsed]`.
ref_files:
  - app/main.py
check:
  question: Suppose `--limit 10 --window 10`. Window 0 had 10 requests and Window 1 has 0 so far. At
    `t = 12.0`, what is the sliding window counter estimate?
  options:
    - 2
    - 8
    - 10
  answer: 1
  explanation: Two seconds into Window 1, 80% of the rolling 10-second span overlaps Window 0, so the
    estimate is `10 * (1 - 2/10) + 0 = 8.0`.
---

Sliding window logs are exact but memory-hungry. Fixed windows use O(1) memory but allow
2x boundary spikes. The **sliding window counter** (popularized by Cloudflare) blends both:
it keeps only **two counters** per key — the current window and the previous window — and
estimates the rolling count with linear interpolation.

## Your task

Add support for `sliding-window-counter` to the `sim` subcommand:

```bash
python -m app.main sim sliding-window-counter --limit <N> --window <W>
```

Formula at timestamp `now` in window `win_id = math.floor(now / window)`:

```text
elapsed   = now - win_id * window
weight    = 1.0 - (elapsed / window)
estimated = prev_count * weight + curr_count
```

- Allow if `estimated + 1 <= limit` (within `EPS = 1e-9`). Increment `curr_count` and output
  `ALLOW <remaining_int>`, where `remaining_int = floor(limit - (estimated + 1) + EPS)`.
- Deny otherwise. Output `DENY <retry_after_float_2dp>`, where `retry_after` is the shortest
  delay `dt` until `estimated` drops low enough to admit the request (or until the end of
  the current window if `curr_count + 1 > limit`).

## What you need to know

Rotating windows correctly handles quiet gaps:

- `win_id == curr_id`: stay in the current window.
- `win_id == curr_id + 1`: previous becomes current, current resets to `0`.
- `win_id > curr_id + 1`: at least one full window was completely idle, so previous is `0`
  and current resets to `0`.

Solving for `retry_after` when `effective_prev > 0`:

```python
target_prev = limit - curr_count - 1
if target_prev >= 0:
    dt = window * (1.0 - target_prev / effective_prev) - elapsed
    retry_after = max(0.0, min(dt, window - elapsed))
else:
    retry_after = window - elapsed
```

Check with an example: `limit = 10, window = 10`, `prev = 10, curr = 2`, `now = 12.0`
(`elapsed = 2`). `target_prev = 10 - 2 - 1 = 7`, so `dt = 10 * (1 - 7/10) - 2 = 1.00`.
At `t = 13.0`, the estimate drops to `10 * 0.7 + 2 = 9.0`, and the request fits!


## Weighted interpolation across two windows

```text
[ prev window: count=4 ][ cur window: elapsed=25%, count=1 ]
estimate = 1 + 4 * (1 - 0.25) = 4.0  ──► blocks burst spike in O(1) memory!
```

## Step by step

1. Create `SlidingWindowCounterLimiter` storing `(curr_id, curr_count, prev_id, prev_count)` per key.
2. Implement the three-branch window rotation logic whenever `now` advances.
3. Compute `elapsed`, `weight`, and `estimated` using `effective_prev = prev_count if prev_id == win_id - 1 else 0.0`.
4. Check admission against `limit + EPS`; on allow, update `curr_count` and floor the remaining quota.
5. On deny, compute exact `retry_after` using the linear overlap formula above.

## Try it yourself

```bash
python -c 'print("\n".join([f"{i*0.5:.1f} alice" for i in range(10)] + ["12.0 alice"]*3 + ["13.0 alice"]))' | \
  python -m app.main sim sliding-window-counter --limit 10 --window 10
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Carrying `prev_count` across multiple idle windows** — jumping from `t = 0` to `t = 25` with `window = 10` means window 1 had zero traffic, not window 0's count.
- **Forgetting to clamp `remaining` with `math.floor(... + EPS)`** — float subtraction like `10 - (8.0 + 1.0)` can occasionally print `0.999999999999` if rounded carelessly.
- **Returning `window - elapsed` on every denial** — that over-reports `retry_after` whenever waiting a fraction of a window lets the previous window's weight decay enough.
