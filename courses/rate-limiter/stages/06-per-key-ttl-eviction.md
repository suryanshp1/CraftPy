---
order: 6
id: per-key-ttl-eviction
title: Per-key TTL eviction & stats
difficulty: medium
extension: base
estimate: 25
concepts:
- tenant isolation
- idle TTL eviction
- memory bounds
- runtime stats JSON
test: test_06_per_key_ttl_eviction.py
hints:
- Centralize `last_seen: dict[str, float]`, `evicted_keys`, `allowed_count`, and `denied_count` inside a shared `BaseLimiter` class so every algorithm gets TTL eviction and stats identically.
- Before checking each incoming request at `now`, find every key in `last_seen` where `now - ts > ttl + 1e-9`, delete it from both `last_seen` and the algorithm's state dict, and increment `evicted_keys`.
- 'When `--stats` is passed, print one final line after all decisions: `STATS {"active_keys": ..., "evicted_keys": ..., "allowed": ..., "denied": ...}`.'
ref_files:
- app/main.py
check:
  question: What happens in production if a per-key rate limiter never evicts idle keys?
  options:
  - One-off client IPs and API keys cause unbounded memory growth until the process crashes
  - Requests gradually slow down to zero because timestamps overflow 64-bit floats
  - Denied clients permanently bypass the limiter
  answer: 0
  explanation: Every unique IP or ephemeral token allocates a dictionary entry; without TTL eviction, memory leaks continuously under real internet traffic.
---

A rate limiter that keeps one entry per client IP forever is a slow memory leak waiting for
an attack or a busy day. In this stage you verify clean **tenant isolation** across keys
and add **idle key TTL eviction** plus a `--stats` summary line so you can prove inactive
keys are actually reclaimed.

## Your task

Extend `sim` with two optional flags that work across **all five** algorithms:

```bash
python -m app.main sim <algo> [algo flags] --ttl <T> --stats
```

1. **Per-key isolation**: traffic from `alice` must never affect `bob`'s remaining quota,
   window counts, or bucket level.
2. **Idle TTL eviction (`--ttl T`)**: before processing each request at timestamp `now`,
   evict every tracked key whose idle duration is **strictly greater** than `T`:

   ```text
   now - last_seen[key] > T
   ```

   Update `last_seen[key] = now` after checking the incoming request (whether allowed or
   denied). Every deleted key increments `evicted_keys` by `1`.
3. **Stats output (`--stats`)**: after printing all `ALLOW` / `DENY` lines, print one final
   line starting with `STATS ` followed by valid JSON:

   ```text
   STATS {"active_keys": 1, "evicted_keys": 2, "allowed": 5, "denied": 1}
   ```

## What you need to know

Putting TTL tracking inside a shared `BaseLimiter` template avoids duplicating eviction
logic five times:

```python
def check(self, key: str, now: float, cost: float = 1.0) -> Decision:
    with self._lock:
        self._evict_expired(now)
        decision = self._check_key(key, now, cost)
        self._last_seen[key] = now
        ...
```

Notice the strict `>` boundary: with `--ttl 5`, a key last seen at `0.0` is **still active**
at `5.0` (`5.0 - 0.0 == 5.0`), and gets evicted at `5.01` (`5.01 - 0.0 > 5.0`). Adding a
small `EPS` avoids treating `5.0 - 0.0 = 5.000000000000001` as expired.

## Step by step

1. Add `BaseLimiter` holding `_lock`, `_last_seen`, `evicted_keys`, `allowed_count`, and `denied_count`.
2. Require each subclass to implement `_delete_state(key)` and `_check_key(key, now, cost)`.
3. Implement `_evict_expired(now)` to collect expired keys first (never mutate a dict while iterating it), delete them from `_last_seen` and subclass state, and increment `evicted_keys`.
4. Add `--ttl` (float) and `--stats` (`action="store_true"`) to the `sim` argparse subparser.
5. After the stdin loop, emit `f"STATS {json.dumps(limiter.stats())}"` when `args.stats` is set.

## Try it yourself

```bash
printf "0.0 alice\n1.0 bob\n2.0 bob\n2.5 bob\n6.0 carol\n9.0 carol\n" | \
  python -m app.main sim fixed-window --limit 2 --window 10 --ttl 5 --stats
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Mutating `_last_seen` while iterating over `.items()`** — Python raises `RuntimeError: dictionary changed size during iteration`. Build a list of expired keys first.
- **Using `>=` instead of `>` for TTL expiry** — at exact age `== ttl`, the key must remain active until strictly after `ttl`.
- **Running eviction only for `key` instead of all tracked keys** — if `alice` stops talking forever, her entry would never be removed unless you sweep other idle keys on incoming traffic.
