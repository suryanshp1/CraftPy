---
order: 4
id: token-bucket
title: Token bucket
difficulty: medium
extension: base
estimate: 25
concepts:
- token bucket
- burst capacity
- lazy continuous refill
test: test_04_token_bucket.py
hints:
- Each key starts with a **full** bucket (`tokens = capacity, last_ts = now`) the first time it is seen.
- "On every request, refill lazily: `tokens = min(capacity, tokens + max(0.0, now - last_ts) * refill)` and set `last_ts = now`."
- If `tokens + 1e-9 >= 1`, subtract `1` and print `ALLOW <floor(tokens + 1e-9)>`. Otherwise leave `tokens` unchanged and print `DENY <(1 - tokens) / refill>` to 2 decimals.
ref_files:
- app/main.py
check:
  question: Why do production APIs usually prefer a token bucket over a fixed window?
  options:
  - It handles short legitimate bursts while enforcing a smooth sustained refill rate
  - It forbids any burst larger than 1 request per second
  - It stores every request timestamp permanently for auditing
  answer: 0
  explanation: A client that has been idle accumulates up to `capacity` tokens to burst cleanly, then converges smoothly to `refill` tokens per second.
---

Window algorithms think in discrete time intervals. Real API traffic is burstier: a user
opens a dashboard, fires 5 parallel requests immediately, and then sits idle for 20 seconds.
The **token bucket** models this naturally — think of a bucket that holds up to `capacity`
tokens, refills continuously at `refill` tokens per second, and charges one token per
request.

## Your task

Add support for `token-bucket` to the `sim` subcommand:

```bash
python -m app.main sim token-bucket --capacity <C> --refill <R>
```

- `--capacity` is the maximum tokens a key can hold (new keys start **full** at `capacity`).
- `--refill` is the continuous refill rate in tokens per second.
- If the bucket has at least `1` token (within `EPS = 1e-9`), subtract `1` and output
  `ALLOW <remaining_int>` using `floor(tokens + EPS)`.
- Otherwise leave `tokens` untouched and output `DENY <retry_after_float_2dp>`, where
  `retry_after = (1 - tokens) / refill`.

Example with `--capacity 3 --refill 2`:

| Input | Tokens after refill | Decision | Tokens after |
|---|---|---|---|
| `0.0 alice` | `3.0` | `ALLOW 2` | `2.0` |
| `0.0 alice` | `2.0` | `ALLOW 1` | `1.0` |
| `0.0 alice` | `1.0` | `ALLOW 0` | `0.0` |
| `0.0 alice` | `0.0` | `DENY 0.50` | `0.0` |
| `0.25 alice` | `0.5` | `DENY 0.25` | `0.5` |
| `0.5 alice` | `1.0` | `ALLOW 0` | `0.0` |
| `10.0 alice` | `3.0` (capped) | `ALLOW 2` | `2.0` |

## What you need to know

Notice there is **no background thread** refilling buckets every millisecond. Instead, you
use **lazy refill**: only when a request arrives do you compute how much time elapsed since
`last_ts`, add `elapsed * refill`, and cap at `capacity`. This scales cleanly to millions
of idle keys at zero CPU cost.

Also note that `tokens` is a `float` internally even though `ALLOW <remaining>` prints a
floored integer. Preserving fractional tokens ensures that two `0.25s` waits at `refill = 2`
accumulate into a full `1.0` token at `t = 0.5`.

## Step by step

1. Create `TokenBucketLimiter(capacity, refill)` storing `(tokens, last_ts)` per key.
2. When a key is unseen, initialize `(capacity, now)` — it begins full.
3. For seen keys, compute `elapsed = max(0.0, now - last_ts)`, clamp `tokens = min(capacity, tokens + elapsed * refill)`, and update `last_ts = now`.
4. Check `tokens + EPS >= 1`; deduct and floor remaining on allow.
5. On deny, compute `deficit = 1 - tokens` and `retry_after = deficit / refill` without altering `tokens`.

## Try it yourself

```bash
printf "0.0 alice\n0.0 alice\n0.0 alice\n0.0 alice\n0.25 alice\n0.5 alice\n10.0 alice\n" | \
  python -m app.main sim token-bucket --capacity 3 --refill 2
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Truncating `tokens` to `int` after each refill** — dropping fractional credit breaks steady refill rates like `0.5` tokens/sec when requests arrive every `1.0s`.
- **Starting new keys with `0` tokens** — new clients should be able to send their first request immediately.
- **Forgetting to cap at `capacity`** — an idle client returning after an hour must not build up an infinite burst budget.
