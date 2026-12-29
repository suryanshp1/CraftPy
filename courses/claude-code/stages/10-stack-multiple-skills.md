---
order: 10
id: stack-multiple-skills
title: Stack multiple skills
difficulty: medium
extension: skills
estimate: 20
concepts:
- composition
- ordered parsing
- prompt assembly
test: test_10_stack_skills.py
hints:
- Loop while `remaining` starts with `/<name>` where `<name>` is in `skills`.
- Collect matched skills in a list, then render each one with the same trailing `remaining` arguments.
- Preserve invocation order when appending them to `messages`.
ref_files:
- app/main.py
check:
  question: When stacking multiple leading `/skill-a /skill-b task` invocations, what should happen at
    the first non-skill token?
  options:
    - Stop peeling slash commands and preserve the entire remainder of the string as the shared
      argument/task payload
    - Continue scanning and delete every word containing `/`
    - Discard the earlier skills and keep only the last one
  answer: 0
  explanation: Stopping cleanly at the first unknown token keeps stacked skills ordered and preserves
    paths like `/api/users` in the prompt.
---

Real tasks rarely fit a single checklist. Users often want to combine focused skills in one
prompt — for example:

```bash
python -m app.main -p "/style /security auth.py" --skills-dir ./skills
```

## Your task

Support stacking **multiple leading `/skill-name` invocations** in a single prompt:

1. Repeatedly peel off leading `/<name>` tokens while `<name>` is a known skill.
2. Stop as soon as the next token is not a known `/skill-name` — everything left is `args`.
3. Render every matched skill **in the order written**, passing the shared `args` to each.
4. Append each rendered skill to `messages` in order before calling the LLM.

## Step by step

1. Write `parse_leading_skills(prompt, skills) -> tuple[list[Skill], str]`.
2. In `Agent.run()`, iterate over `invoked` in order and append each `render_skill(skill, remaining)`.
3. Stop scanning at the first unrecognized `/token` so file paths like `/etc/hosts` remain
   intact inside `args`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Reversing or sorting skills alphabetically** — `/style /security` must place `style`
  before `security` in the prompt context.
- **Using `if` instead of `while`** — only parses the first skill and leaves `/security`
  stuck inside `args`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 10
python tester.py 10
```

Use `python tester.py -v 10` if you want the full pytest assertion diff.
