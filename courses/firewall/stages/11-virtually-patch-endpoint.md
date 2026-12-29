---
order: 11
id: virtually-patch-endpoint
title: Virtually patch an endpoint
difficulty: hard
extension: base
estimate: 40
concepts:
  - virtual patching
  - zero-day mitigation
  - allowlisting
  - HTTP parameter pollution
test: test_11_virtually_patch_endpoint.py
hints:
  - Support exact normalized path matching AND trailing wildcard prefix matching like `/api/items/*`.
  - Collect parameter values from both query string (`parse_qsl`) AND parsed JSON/form bodies into a
    dict mapping lowercase param name -> list of values.
  - Check **every** value in the list for each parameter so HTTP Parameter Pollution
    (`?sort=name&sort=secret_col`) cannot sneak a bad value past the patch.
ref_files:
  - app/main.py
check:
  question: When is a virtual patch at the WAF most valuable?
  options:
    - As a permanent replacement for fixing application bugs
    - Immediately mitigating a known vulnerable route/parameter in minutes while engineering
      prepares a real code fix
    - When tuning TLS cipher suites
  answer: 1
  explanation: Virtual patches buy critical remediation time without risky emergency redeploys or
    blocking unrelated endpoints.
---

Suppose a security researcher reports a critical injection bug in `GET /api/users?sort=...` on
Friday afternoon, and the backend team cannot redeploy until Monday. With a **virtual patch**,
you shield the exact vulnerable route and parameter at the firewall in seconds — without
touching application code or breaking other endpoints.

## Your task

Read `"virtual_patches"` from `--rules <rules.json>`:

```json
{
  "virtual_patches": [
    {
      "id": "VP-SORT-01",
      "method": "GET",
      "path": "/api/users",
      "param": "sort",
      "allow": ["name", "created_at"]
    },
    {
      "id": "VP-ROLE-02",
      "method": "POST",
      "path": "/api/profile",
      "param": "role",
      "deny_pattern": "^(admin|superuser)$"
    },
    {
      "id": "VP-ITEM-03",
      "method": "GET",
      "path": "/api/items/*",
      "param": "version",
      "allow_pattern": "^[0-9]+$"
    }
  ]
}
```

For each patch:

- Match HTTP `method` (case-insensitive, or `"*"` for any) and normalized `path` (exact match
  or trailing `/*` prefix match).
- Look up `param` (case-insensitive) across **both** query string and JSON/form body values.
- If `param` is missing, allow the request unless `"required": true`.
- Check every value present (stopping **HTTP Parameter Pollution** like
  `?sort=name&sort=evil`):
  - `allow`: normalized value must appear in the allowlist.
  - `allow_pattern`: normalized value must match `re.fullmatch`.
  - `deny_pattern`: normalized value must **not** match `re.search`.
- On violation:
  - Record `"virtual_patch:<id>"` in `rules` and `reason`.
  - In `enforce` mode, return `403 Forbidden` with `{"error": "blocked", "reason": "virtual_patch:<id>", "request_id": "..."}` and log `"action": "block"`.
  - In `monitor` mode, forward and log `"action": "monitor"`.
- Unrelated routes (e.g. `/api/reports?sort=anything`) must remain completely unaffected.

## Congratulations!

You just built a complete, pure-Python Web Application Firewall covering reverse proxying,
header hardening, fail-safe handling, JSONL auditing, multi-pass normalization, additive anomaly
scoring, character n-gram Naive Bayes ML, monitor/enforce tuning, body inspection, outbound DLP,
and virtual patching.

## Run all tests

```bash
python tester.py --all
```

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 11
python tester.py 11
```

Use `python tester.py -v 11` if you want the full pytest assertion diff.

## Common mistakes

- **Checking only the first value of a repeated query parameter** — HTTP parameter pollution (`?id=1&id=admin`) bypasses naive dict lookups; validate every value returned by `parse_qs`.
- **Relying on blocklists for a known zero-day endpoint** — prefer strict allowlisting (allowed method, exact parameter schema, safe types/ranges) on the targeted route.
- **Matching unnormalized paths** — normalize double slashes, trailing slashes, and percent-encoded segments before checking whether the virtual patch applies.
