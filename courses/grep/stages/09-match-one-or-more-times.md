---
order: 9
id: match-one-or-more-times
title: Match one or more times
difficulty: hard
extension: base
estimate: 30
concepts:
  - quantifiers
  - backtracking
  - CPS
test: test_09_plus_quantifier.py
hints:
  - After parsing an atom (literal, class, group, wildcard), peek for `+`. If present, wrap it in
    `Repeat(atom, min_count=1, max_count=None)`.
  - Don't just consume greedily and commit — try matching as many repetitions as possible and
    **backtrack** if the rest of the pattern fails (consider `a+a` matching `"aaa"`).
ref_files:
  - app/main.py
check:
  question: Against `"aaab"`, why must a recursive matcher for `a+ab` backtrack after greedily
    consuming all three `a`s?
  options:
    - Because `+` only matches even counts
    - Because `a+` grabbed the `a` needed by the literal `a` token that follows it
    - Because `b` resets the anchor
  answer: 1
  explanation: Greedy quantifiers try the longest match first and yield characters one by one until
    the rest of the pattern succeeds.
---

The `+` quantifier means **one or more times** for the element immediately before it. For
example, `ca+t` matches `"cat"`, `"caat"`, and `"caaaat"`, but not `"ct"`.

## Your task

Support `+` after any atom (literals, `\d`, `\w`, character classes, wildcards, and groups).
Make sure backtracking works on patterns like `a+a` against `"aaa"`.

## What you need to know

A naive loop that eats all `'a'` characters and never gives any back fails on `a+a` vs
`"aaa"` because the greedy `+` leaves zero `'a'` characters for the final `a`.

Using **continuation-passing style (CPS)** solves backtracking cleanly for every quantifier
you will build in this course (`+`, `?`, `*`, `{n}`, `{n,}`, `{n,m}`):

```python
def match_repeat(inner, min_c, max_c, text, pos, caps, cont, count=0):
    if max_c is None or count < max_c:
        def after_one(new_pos, new_caps):
            if count >= min_c and new_pos == pos:
                return None  # guard against zero-width infinite loops
            return match_repeat(inner, min_c, max_c, text, new_pos, new_caps, cont, count + 1)
        res = match_node(inner, text, pos, caps, after_one)
        if res is not None:
            return res
    if count >= min_c:
        return cont(pos, caps)
    return None
```

Because it tries `after_one` first and only calls `cont` if matching more fails, `+` is
**greedy** and backtracks automatically one repetition at a time.


## Greedy backtracking trace (`a+b` vs `"aaab"`)

```text
a+ consumes "aaa" ─► match 'b' at index 3 ─► SUCCESS!

a+a vs "aaa":
  1. a+ tries "aaa" ─► next 'a' hits EOF ─► backtrack!
  2. a+ yields one  ─► "aa" + 'a'       ─► SUCCESS!
```

## Step by step

1. Add a `Repeat(node, min_count, max_count)` AST node.
2. After `parse_atom()` in `parse_seq()`, check if the next character is `+` and wrap the
   atom in `Repeat(atom, 1, None)`.
3. Implement `match_repeat()` using continuations (or explicit backtrack recursion).

## Try it yourself

```bash
echo -n "caaat" | python -m app.main -E 'ca+t'
echo $?   # 0

echo -n "aaa" | python -m app.main -E 'a+a'
echo $?   # 0

echo -n "ct" | python -m app.main -E 'ca+t'
echo $?   # 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **No backtracking** — eating all matching characters without falling back breaks `a+a`
  and `^\d+5$`.
- **Infinite loop on zero-width inner matches** — guard with `if count >= min_c and new_pos == pos: return None`.
