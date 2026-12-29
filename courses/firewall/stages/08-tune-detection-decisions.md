---
order: 8
id: tune-detection-decisions
title: Tune detection decisions
difficulty: medium
extension: base
estimate: 25
concepts:
  - false positives
  - threshold tuning
  - shadow/monitor mode
test: test_08_tune_detection_decisions.py
hints:
  - "Separate *detection* (`would_block = hard_block or total_score >= threshold`) from
    *enforcement* (`if would_block and mode == 'enforce': return 403`)."
  - 'In `monitor` mode, forward the request to upstream as normal and log `"action": "monitor"` with
    `"would_block": true`.'
  - Test both a strict threshold (e.g. `4`) and a relaxed threshold (e.g. `12`) against
    single-signal vs multi-signal requests.
ref_files:
  - app/main.py
check:
  question: What is the practical purpose of a `challenge` or `log-only` band between `allow` and `block`?
  options:
    - To speed up TCP handshakes
    - To measure false positives and apply friction to borderline traffic before hard-blocking real
      users
    - To compress JSON responses
  answer: 1
  explanation: Tiered thresholds let operators tune sensitivity safely on real traffic without causing
    instant outages.
---

Flipping a brand-new WAF straight into blocking mode on production traffic is the fastest way
to page yourself at 3 AM. Real teams **tune thresholds** and roll out rules in **monitor
(shadow) mode** first so they can measure false positives safely.

## Your task

Support two decision-tuning CLI flags:

- `--threshold <int>` (default `5`): block only when `total_score >= threshold`.
  - A lower threshold (`4`) blocks single medium-weight signals like `../summary.txt`.
  - A higher threshold (`12`) lets isolated mild signals pass while still stopping multi-signal
    attacks (such as `../../../../etc/passwd` + ML bonus).
- `--mode enforce|monitor` (default `enforce`):
  - **`enforce`**: return `403 Forbidden` when `would_block` is true and log
    `"action": "block"`.
  - **`monitor`**: **forward** the request to upstream (returning its real status code) while
    writing an audit entry with `"action": "monitor"`, `"would_block": true`, `score`,
    `ml_score`, and `rules`.

## Rollout workflow in production

1. Ship new rules in `--mode monitor` for 24–72 hours.
2. Query `audit.jsonl` for `"action": "monitor"` to inspect every request that *would* have
   been blocked.
3. Adjust `--threshold` or refine noisy rules until false positives disappear.
4. Flip to `--mode enforce`.

## Try it yourself

```bash
python -m app.main --listen 8080 --upstream http://127.0.0.1:9000 --mode monitor --log audit.jsonl
curl -i "http://127.0.0.1:8080/api/comment?text=%3Cscript%3Ealert(1)%3C/script%3E"
cat audit.jsonl
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Dropping logs in monitor/shadow mode** — monitor mode must forward the request to upstream *and* still emit the JSONL alert with `"action": "monitor"` (or `"log"`).
- **Hardcoding thresholds instead of honoring CLI flags** — read the configured block threshold so operators can tune precision vs recall without editing code.
- **Counting ML probability directly without normalizing scale** — combine heuristic anomaly scores and ML confidence on a consistent decision boundary.
