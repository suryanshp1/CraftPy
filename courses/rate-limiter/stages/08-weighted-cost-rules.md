---
order: 8
id: weighted-cost-rules
title: Weighted costs & path rules
difficulty: hard
extension: base
estimate: 30
concepts:
- weighted rate limiting
- atomic admission check
- exempt health endpoints
- JSON rule configuration
test: test_08_weighted_cost_rules.py
hints:
- Parse `--rules <json_file>` into a `CostRules(default_cost, paths)` helper. Match exact paths first, then the longest matching path prefix, and fall back to `default_cost`.
- When `cost <= 0`, return `ALLOW` immediately with the current remaining quota **without** consuming tokens, incrementing counts, or increasing water level.
- On denial (`remaining < cost`), return `DENY` **without** partially draining tokens — e.g. a cost-`3` request hitting a bucket with `2` tokens must leave all `2` tokens intact for cheaper requests.
ref_files:
- app/main.py
check:
  question: A token bucket has 2 tokens left. A client calls `/export` (cost 5), which returns 429, and immediately calls `/profile` (cost 1). What should happen?
  options:
  - "`/profile` gets 429 because `/export` drained the last 2 tokens"
  - "`/profile` gets 200 with 1 token remaining because the denied `/export` must not partially drain the bucket"
  - Both endpoints return 200 and drive tokens to -4
  answer: 1
  explanation: Rate-limit checks must be atomic; a rejected high-cost request leaves the bucket completely untouched so cheaper requests (and exempt routes) keep working.
---

Not all API calls cost the same. A liveness probe on `/health` should never be throttled,
a normal profile read might cost `1`, a full-text `/search` might cost `3`, and a CSV
`/export` might cost `5`. In this final stage you add **weighted request costs** and
**JSON path rules** to both `sim` and `serve`.

## Your task

### 1. Weighted `sim` mode

Accept an optional 3rd token on each `stdin` line:

```text
<timestamp_float> <key> <cost_or_path>
```

- If `--rules <json_file>` is passed and the 3rd token starts with `/`, look up its cost in
  the rules file.
- Otherwise parse the 3rd token as a float cost (`default 1.0`, or `default_cost` from rules
  when omitted).

### 2. Path rules in `serve` mode

Accept `--rules <json_file>` on `serve`, matching this JSON schema:

```json
{
  "default_cost": 1,
  "paths": {
    "/health": 0,
    "/search": 3,
    "/export": 5
  }
}
```

- **Exempt routes (`cost == 0`)**: always return `200` (even when remaining quota is `0`)
  and do **not** consume any quota. Report `"cost": 0` in the JSON body.
- **Atomic check**: if remaining tokens `< cost`, return `429` **without** draining any
  tokens.
- **Retry-after for weighted cost**: compute time until the **full** `cost` is available:
  - Token bucket: `(cost - tokens) / refill`
  - Leaky bucket: `(level + cost - capacity) / rate`
- Emit integer `cost` in JSON when `cost` is a whole number (e.g. `0`, `1`, `3`, `5`).

## What you need to know

Checking exact matches before longest prefix matches lets you write concise rules like
`{"/api": 2, "/api/export": 5, "/health": 0}` cleanly:

```python
def cost_for(self, path: str) -> float:
    if path in self.paths:
        return self.paths[path]
    # Check longest segment-aligned prefix match
    best_prefix = ""
    best_cost = None
    for prefix, cost in self.paths.items():
        if not prefix or prefix == "/":
            continue
        norm = prefix.rstrip("/")
        if path.startswith(norm + "/") or (prefix.endswith("/") and path.startswith(prefix)):
            if len(prefix) > len(best_prefix):
                best_prefix = prefix
                best_cost = cost
    return self.default_cost if best_cost is None else best_cost
```

Because `urlsplit(self.path).path` strips query parameters, `/export?format=csv` matches
the `/export` rule and echoes `"path": "/export"` in the JSON response.

## Step by step

1. Add `CostRules.from_file(path)` validating non-negative `default_cost` and path entries.
2. Add `--rules` to both `sim` and `serve` parsers.
3. Update `cost` handling in every limiter's `_check_key` so `cost <= 0` returns `ALLOW` without mutating state and denials never partially drain capacity.
4. In `sim`, parse the optional 3rd field as either a rule-resolved path (when `--rules` is set and it starts with `/`) or a numeric float cost.
5. In `serve`, look up `cost = rules.cost_for(path)` and include it in the `200` JSON body.

## Try it yourself

```bash
printf '{"default_cost":1,"paths":{"/health":0,"/search":3,"/export":5}}\n' > /tmp/rules.json
printf "0.0 alice /health\n0.0 alice /export\n0.0 alice /search\n0.0 alice /other\n" | \
  python -m app.main sim token-bucket --capacity 6 --refill 0.5 --rules /tmp/rules.json
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Partially draining tokens on denial** — never subtract `cost` before verifying `tokens + EPS >= cost`.
- **Blocking `/health` when the bucket is empty** — check `if cost <= 0:` *before* the admission comparison so exempt endpoints always succeed.
- **Matching rules against raw `self.path` with query strings** — `/export?limit=100` misses the `/export` exact rule unless you strip query parameters first.
