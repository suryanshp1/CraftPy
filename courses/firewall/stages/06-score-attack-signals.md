---
order: 6
id: score-attack-signals
title: Score attack signals
difficulty: medium
extension: base
estimate: 40
concepts:
  - OWASP CRS
  - additive anomaly scoring
  - SQLi
  - XSS
  - LFI
  - command injection
test: test_06_score_attack_signals.py
hints:
  - Assign each regex rule a `(rule_id, weight, compiled_pattern)` tuple — high-confidence attacks
    get `4–5`, supporting signals get `3`.
  - Count each rule ID at most once per request so repeating a word doesn't artificially multiply
    its score.
  - Block when `score >= args.threshold` (default `5`) and record both `score` (int) and `rules`
    (list of rule IDs) in the JSONL audit log.
ref_files:
  - app/main.py
check:
  question: What is the main advantage of anomaly scoring over instant single-keyword blocking?
  options:
    - It removes the need for logging
    - Weak signals like "select" alone do not break normal users, while combined signals still block
      real exploits
    - It encrypts HTTP bodies automatically
  answer: 1
  explanation: Summing weighted signals lowers false positives on benign prose while catching
    multi-token attack payloads reliably.
---

A single blocklist can never enumerate every exploit. On the other hand, blocking on any weak
keyword (like `select` or `--`) breaks legitimate users searching for *"select your plan"*.

Production WAFs like ModSecurity with the **OWASP Core Rule Set (CRS)** solve this with
**additive anomaly scoring**: every suspicious signal adds points to a request's score, and the
firewall blocks only when the total crosses `--threshold` (default `5`).

## Your task

Add weighted regex signal rules evaluated against normalized request inputs across four attack
families:

1. **SQL Injection (SQLi)**:
   - `sqli-union-select` (`+5`): `union (all) select`
   - `sqli-tautology` (`+5`): `' or '1'='1`, `or 1=1`
   - `sqli-stacked-query` (`+4`): `; drop|delete|insert|update|alter|truncate`
   - `sqli-time-blind` (`+4`): `sleep(`, `benchmark(`, `pg_sleep(`, `waitfor delay`
   - `sqli-comment-bypass` (`+3`): comment/quote bypass patterns
2. **Cross-Site Scripting (XSS)**:
   - `xss-script-tag` (`+5`): `<script` or `</script`
   - `xss-event-handler` (`+4`): `onerror=`, `onload=`, `onclick=`, etc.
   - `xss-js-uri` (`+4`): `javascript:`
   - `xss-dangerous-tag` (`+3`): `<iframe`, `<svg`, `<object`, `<embed`
3. **Path Traversal / LFI**:
   - `lfi-dotdot` (`+4`): `../`
   - `lfi-sensitive-file` (`+5`): `/etc/passwd`, `/etc/shadow`, `/proc/self/environ`, `win.ini`
4. **Command Injection**:
   - `cmdi-shell-chain` (`+4`): `; cat`, `| whoami`, `&& ls`, etc.
   - `cmdi-subshell` (`+4`): `$(...)` or backtick command substitution
   - `cmdi-ifs-bypass` (`+3`): `${ifs}`

When `total_score >= threshold`:

- Block with `403 Forbidden`.
- Write `score` and `rules` (list of matched rule IDs) to the audit log.
- Ensure ordinary requests (like `/api/search?q=python+programming`) score `0` and return `200`.

## Step by step

1. Define `SIGNAL_RULES` as a list of `(rule_id, weight, re.compile(...))`.
2. Write `score_signals(texts)` returning `(total_score, matched_rule_ids)` with deduplication.
3. Combine with explicit `rules.json` matches and compare `total_score >= args.threshold`.
4. Include `score` and `rules` in every audit log record.

## Try it yourself

```bash
curl -i "http://127.0.0.1:8080/api/users?q=1+union+all+select+username,password+from+users"
curl -i "http://127.0.0.1:8080/api/search?q=python+programming"
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Blocking on the first weak regex match** — sum rule weights across SQLi, XSS, LFI, and command-injection signals and compare the total score to the threshold so single benign keywords do not false-positive.
- **Forgetting to record matched rule IDs** — include every triggered rule ID and the final anomaly score in the audit log so tuning and triage stay actionable.
- **Skipping normalization before scoring** — run signal regexes on the canonicalized inputs from Stage 5, not raw percent-encoded strings.
