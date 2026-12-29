---
order: 11
id: run-a-script-bundled-with-a-skill
title: Run a script bundled with a skill
difficulty: medium
extension: skills
estimate: 25
concepts:
- CLAUDE_SKILL_DIR
- bundled scripts
- skill assets
- Bash tool
test: test_11_skill_script.py
hints:
- Replace both `${CLAUDE_SKILL_DIR}` and `$CLAUDE_SKILL_DIR` with `str(skill.directory)` (resolved absolute
  path).
- List files found inside `<skill-dir>/scripts/` in the rendered skill block.
- The LLM executes the script using the `Bash` tool you built in Stage 6 — no new tool is needed!
ref_files:
- app/main.py
check:
  question: Why substitute `${CLAUDE_SKILL_DIR}` with an absolute path instead of relying on relative
    paths like `./scripts/audit.py`?
  options:
    - The Bash tool runs in the user project directory, NOT inside the skill folder, so relative
      script paths fail with FileNotFoundError
    - Python cannot import modules from absolute paths
    - Relative paths ignore file permissions
  answer: 0
  explanation: Resolving bundled script paths absolutely keeps skills portable regardless of where the
    user launches the agent.
---

Instructions tell an LLM *what* to do; **bundled scripts** give it reliable, deterministic
code to run — linters, migration helpers, schema validators, or release checkers — without
re-inventing them on every prompt.

## Your task

When loading and rendering a skill:

1. Discover any files inside `<skill-dir>/scripts/` (sorted).
2. Replace `${CLAUDE_SKILL_DIR}` (and `$CLAUDE_SKILL_DIR`) in the skill body with the
   skill folder's **absolute path**.
3. Include `Base directory: <abs path>` and list bundled scripts in the rendered skill block.
4. Let the model execute the script through your existing `Bash` tool and return its output.

## Example folder layout

```text
skills/
└── audit/
    ├── SKILL.md
    └── scripts/
        └── audit.py
```

Inside `SKILL.md`:

```markdown
Run this command with Bash:
python3 ${CLAUDE_SKILL_DIR}/scripts/audit.py $ARGUMENTS
```

After rendering, the model receives the exact absolute path so it works regardless of the
current working directory.

## Step by step

1. When loading each skill in `load_skills()`, collect files under `entry / "scripts"`.
2. In `render_skill()`, substitute `${CLAUDE_SKILL_DIR}` and `$CLAUDE_SKILL_DIR` with
   `str(skill.directory)`.
3. Include the `Base directory:` line and `Bundled scripts:` list in the output.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using a relative path** — when the agent runs inside a user's project directory, relative
  paths to the skill folder break. Always resolve with `.resolve()`.
- **Leaving `${CLAUDE_SKILL_DIR}` unreplaced** — the shell does not define that variable, so
  running it directly in `Bash` expands to an empty string!

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 11
python tester.py 11
```

Use `python tester.py -v 11` if you want the full pytest assertion diff.
