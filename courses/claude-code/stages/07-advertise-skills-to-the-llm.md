---
order: 7
id: advertise-skills-to-the-llm
title: Advertise skills to the LLM
difficulty: medium
extension: skills
estimate: 25
concepts:
- SKILL.md
- frontmatter
- progressive disclosure
- system prompt
test: test_07_advertise_skills.py
hints:
- Scan `<skills-dir>/<folder>/SKILL.md` (and fall back to `.claude/skills` when `--skills-dir` is omitted).
- Parse the `---` YAML frontmatter manually with `str.split(':', 1)` — no PyYAML needed.
- Include only each skill's `name` and `description` in the system prompt, NOT its full body.
ref_files:
- app/main.py
check:
  question: Why do `SKILL.md` systems advertise only `name` and `description` in the system prompt
    instead of injecting every skill body up front?
  options:
    - Progressive disclosure keeps context lean and cheaper, loading full instructions only when a
      skill is actually needed
    - LLMs cannot read Markdown longer than 20 lines
    - YAML frontmatter executes Python automatically
  answer: 0
  explanation: Loading 20 full workflows on every prompt wastes tokens and dilutes attention —
    metadata first, body on demand.
---

Putting every team guideline, checklist, and deployment runbook into one giant system prompt
wastes tokens and degrades model focus. **Skills** solve this with **progressive disclosure**:

1. At startup, advertise only each skill's **name** and **one-line description**.
2. Load the full `SKILL.md` body *only* when the user or model actually invokes that skill.

## Your task

1. When `--skills-dir <dir>` is passed (or `.claude/skills` exists in the current directory),
   discover every subdirectory containing a `SKILL.md` file.
2. Parse its YAML frontmatter between the opening and closing `---` lines to extract:
   - `name` (default to the folder name)
   - `description`
   - `context` (optional, used in Stage 13)
3. Add a `system` message listing each skill's name and description — **without** including
   the skill's body!
4. Advertise the `Skill` tool when at least one skill is loaded:
   - `skill` (required string): name of the skill to invoke
   - `args` (optional string): arguments passed to the skill

## Example `SKILL.md`

```markdown
---
name: code-review
description: Audit diffs for bugs, edge cases, and style issues.
---

Check every changed function for:
1. Unhandled boundary conditions
2. Missing input validation
```

At startup the model only sees:

```text
Available skills (invoke via the `Skill` tool when relevant):
- code-review: Audit diffs for bugs, edge cases, and style issues.
```

## Step by step

1. Write `parse_frontmatter(text)` using only string methods.
2. Write `load_skills(skills_dir)` returning `dict[str, Skill]`.
3. Build the catalog system message and prepend it to `messages`.
4. Define `SKILL_TOOL` and include it in `tools` whenever `skills` is non-empty.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Loading the full body into the system prompt** — defeats progressive disclosure and fails
  the stage test.
- **Requiring PyYAML** — keep the course zero-dependency by splitting `key: value` lines
  between the two `---` fences.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 7
python tester.py 7
```

Use `python tester.py -v 7` if you want the full pytest assertion diff.
