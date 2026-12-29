---
order: 12
id: let-the-model-choose-a-skill
title: Let the model choose a skill
difficulty: medium
extension: skills
estimate: 20
concepts:
- autonomous invocation
- Skill tool
- on-demand loading
test: test_12_model_chooses_skill.py
hints:
- Wire `if name == 'Skill':` in your tool dispatcher to call `_exec_skill(args)`.
- Look up `args['skill']` in `self.skills` and return `render_skill(skill, args.get('args', ''))`.
- If the skill name does not exist, return an error string listing available skill names.
ref_files:
- app/main.py
check:
  question: What makes model-selected skill loading via a `Skill` tool safer than putting every
    workflow in a single giant prompt?
  options:
    - The model pays context cost only for the specific playbook it selects, reducing prompt bloat
      and conflicting instructions
    - It eliminates the need for tool schemas
    - It guarantees the LLM never hallucinates code
  answer: 0
  explanation: On-demand tool-based loading scales cleanly from 3 skills to 50+ without degrading
    reasoning quality.
---

Slash commands work when the *user* remembers the skill name. The real magic happens when
the user writes a natural-language request ("prepare release notes for v2.4.0"), the model
spots the matching description in your catalog, and **calls the `Skill` tool itself**.

## Your task

Implement execution of the `Skill` tool:

1. Accept `{"skill": "<name>", "args": "<optional string>"}`.
2. Look up the requested skill in `self.skills`.
3. Render its full instructions (including `${CLAUDE_SKILL_DIR}`, `$ARGUMENTS`, and bundled
   scripts) and return that string as the `tool` message content.
4. Keep skill bodies **out** of the initial request so unrelated skills never waste context.
5. If an unknown skill name is requested, return a helpful message listing valid names instead
   of crashing.

## Progressive disclosure, full cycle

```text
Turn 1:  system = skill catalog (names + descriptions only)
         user   = "Please prepare release notes for v2.4.0."
         model  -> tool_calls: Skill(skill="release-notes", args="v2.4.0")

Turn 2:  tool   -> full rendered body of release-notes (ONLY that skill!)
         model  -> "Drafted release notes for v2.4.0."
```

## Step by step

1. Add `_exec_skill(args)` to your `Agent` class.
2. Dispatch `name == "Skill"` in `execute_tool()`.
3. Verify the unknown-skill error path returns available skill names.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Eagerly injecting all skills** — breaks progressive disclosure and fails the test
  checking that `RELEASE_TEMPLATE_99` is absent on Turn 1.
- **Ignoring `args` on tool calls** — pass `args.get("args", "")` into `render_skill()` just
  like slash invocations.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 12
python tester.py 12
```

Use `python tester.py -v 12` if you want the full pytest assertion diff.
