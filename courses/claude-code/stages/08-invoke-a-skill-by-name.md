---
order: 8
id: invoke-a-skill-by-name
title: Invoke a skill by name
difficulty: easy
extension: skills
estimate: 15
concepts:
- slash commands
- prompt injection
- skill loading
test: test_08_invoke_skill.py
hints:
- Check if the user's prompt starts with `/<skill-name>` using a regex like `r'^/([A-Za-z0-9._-]+)(?:\s+|$)'`.
- Only treat it as a skill invocation if `<skill-name>` exists in your loaded `skills` dict.
- Append a `system` message containing the rendered skill body before sending the request to the LLM.
ref_files:
- app/main.py
check:
  question: When matching a leading `/skill-name` slash command, why check exact membership in the
    loaded skills map?
  options:
    - So ordinary prompts starting with a file path like `/etc/hosts` are NOT mistaken for a skill
      invocation
    - Slash commands can only be one character long
    - Unknown skills must crash the CLI immediately
  answer: 0
  explanation: Checking against known skill names prevents Unix paths or typos from being silently
    stripped or crashing.
---

Now that skills are discovered, let the user invoke one directly from the prompt using a
slash command like `/security-check`.

## Your task

When the prompt starts with `/<name>` and `<name>` matches a loaded skill:

1. Load that skill's body (from the `SKILL.md` you parsed in Stage 7).
2. Inject the skill body into `messages` (e.g. as a `system` message).
3. Send the conversation to the LLM and print its reply.

If `/<name>` does **not** match a known skill, leave the prompt untouched so normal paths or
unknown slash text pass straight through.

## Step by step

1. Write `render_skill(skill)` returning the skill header and body.
2. Check the start of `args.prompt` for `/<name>`.
3. Insert the rendered skill into `messages` before calling `_run_loop()`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting to keep the skills catalog** — keep advertising the catalog alongside any
  invoked skill body so the model still knows about other skills.
- **Matching unknown slash prefixes** — a prompt like `/etc/hosts` should not be stripped or
  fail just because it starts with `/`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 8
python tester.py 8
```

Use `python tester.py -v 8` if you want the full pytest assertion diff.
