---
order: 7
id: add-ml-detection
title: Add ML detection
difficulty: medium
extension: base
estimate: 45
concepts:
  - Naive Bayes
  - character n-grams
  - Laplace smoothing
  - log-odds
test: test_07_add_ml_detection.py
hints:
  - Extract overlapping character 3-grams and 4-grams from normalized text using a simple sliding
    window.
  - Compute log-odds in log space with Laplace (+1) smoothing so probabilities never underflow to
    zero.
  - 'Support an optional `ml_training` object (`{"benign": [...], "malicious": [...]}`) in
    `rules.json`, falling back to a small built-in starter dataset.'
ref_files:
  - app/main.py
check:
  question: Why do character n-gram Naive Bayes classifiers work surprisingly well on attack payloads?
  options:
    - They execute payloads inside a sandbox VM
    - They capture short structural motifs (like `' o`, `../`, `<sc`) even when keywords are mutated
      or spaced out
    - They replace TLS encryption
  answer: 1
  explanation: Subword character n-grams generalize across whitespace tricks and unfamiliar
    identifiers without word tokenization breaking.
---

Regex rules catch *known* attack shapes well, but struggle with unseen variations that share
subtle character patterns with real payloads. In this stage you add a compact, explainable
**pure-Python machine learning detector** — no NumPy, no scikit-learn, just `Counter` and `math`.

## How character n-gram Naive Bayes works

1. **Tokenize into character n-grams** (lengths 3 and 4):
   `"<script>"` becomes `[" <s", "<sc", "scr", "cri", "rip", "ipt", "pt>", " <sc", ...]`.
   Even slightly mangled payloads still share many n-grams with malicious training examples.
2. **Count occurrences** in two labeled sets (`benign` and `malicious`).
3. **Score new input using log-odds with Laplace smoothing**:
   - Ignore n-grams absent from the vocabulary so unfamiliar neutral words don't bias the result.
   - For each known n-gram `g`:
     `log_odds += math.log(((mal[g] + 1) / (total_mal + V)) / ((ben[g] + 1) / (total_ben + V)))`
   - Dampen correlated n-grams by dividing by `math.sqrt(seen_vocab_grams)`, clamp to `[-20, 20]`,
     and pass through the sigmoid `1 / (1 + math.exp(-scaled))` to get a probability in `[0.0, 1.0]`.

## Your task

1. Implement `CharNgramNaiveBayes` with a built-in labeled starter dataset (~24 benign and ~24
   malicious HTTP examples).
2. If `rules.json` contains `"ml_training": {"benign": [...], "malicious": [...]}`, train on
   those custom examples instead. Also respect optional `"ml_threshold"` (default `0.75`) and
   `"ml_weight"` (default `5`).
3. Score normalized path+query (and later body values) and take the maximum probability as
   `ml_score`.
4. If `ml_score >= ml_threshold`, append `"ml-suspicious"` to `matched_rules` and add
   `ml_weight` to `total_score`.
5. Log `ml_score` (float rounded to 4 decimals) in every JSONL audit entry.

## Security trade-off: don't leak internal scores

Never send `X-WAF-ML-Score` back to the client in production — it acts as an oracle that helps
attackers tune evasions until their score drops just below the threshold. Keep scores strictly
inside your audit logs.

## Run the tests

```bash
python tester.py
```

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 7
python tester.py 7
```

Use `python tester.py -v 7` if you want the full pytest assertion diff.

## Common mistakes

- **Zero-probability collapse** — apply Laplace (+1) smoothing so unseen character n-grams do not zero out class probabilities or trigger `math.log(0)` errors.
- **Underflow from multiplying raw probabilities** — sum log-probabilities instead of multiplying tiny floats across long inputs.
- **Training/inference preprocessing mismatch** — extract character n-grams using the exact same normalization and lowercasing pipeline at prediction time as during training.
