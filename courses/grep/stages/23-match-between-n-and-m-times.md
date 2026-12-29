---
order: 23
id: match-between-n-and-m-times
title: Match between n and m times
difficulty: hard
extension: quantifiers
estimate: 15
concepts:
- bounded quantifiers
- input validation
test: test_23_range_quantifier.py
hints:
- Parse `{n,m}` into `(n, m)` and raise `ValueError` if `m < n`.
- Notice all six quantifiers now share the exact same `Repeat(node, min_c, max_c)` node!
ref_files:
- app/main.py
---

The final brace quantifier form is `{n,m}`: match **at least `n` and at most `m` times**
(inclusive).

## Your task

Support `{n,m}` so `^a{2,4}$` matches `"aa"`, `"aaa"`, and `"aaaa"`, while rejecting `"a"`
and `"aaaaa"`.

## What you need to know

Every quantifier you built in this entire course collapses into a single pair `(min_c, max_c)`:

| Syntax | `(min_c, max_c)` |
| --- | --- |
| `+` | `(1, None)` |
| `?` | `(0, 1)` |
| `*` | `(0, None)` |
| `{n}` | `(n, n)` |
| `{n,}` | `(n, None)` |
| `{n,m}` | `(n, m)` |

That's good compiler design: small, uniform intermediate representations make features cheap.

## Step by step

1. After consuming `,` in `_try_parse_brace_quantifier()`, read digits for `max_c`.
2. Require a closing `}` and validate `max_c >= min_c`.
3. Return `(min_c, max_c)`.

## Try it yourself

```bash
echo -n "aaa" | python -m app.main -E '^a{2,4}$'
echo $?   # 0

echo -n "aaaaa" | python -m app.main -E '^a{2,4}$'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Off-by-one upper bound** — `{2,4}` is inclusive of both `2` and `4`.
- **Silently accepting `{5,2}`** — raise `ValueError` when `max_c < min_c`.
