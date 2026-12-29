---
order: 13
id: run-a-skill-in-a-subagent
title: Run a skill in a subagent
difficulty: hard
extension: skills
estimate: 35
concepts:
- subagents
- context isolation
- context: fork
- recursion guard
test: test_13_skill_subagent.py
hints:
- Check `skill.context == 'fork'` inside `_exec_skill()` (and in direct `/skill` invocation).
- Create a brand-new `sub_messages` list containing only the skill's system prompt and the task args —
  NEVER copy parent `messages`.
- Call `self._run_loop(sub_messages, allow_skills=False)` so the subagent cannot recursively fork forever,
  then return its final text as the parent's tool result.
ref_files:
- app/main.py
check:
  question: Why run noisy tasks (like summarizing a huge log file) inside a forked subagent with its
    own `messages` list?
  options:
    - To keep bulky intermediate tool outputs out of the parent context window, returning only the
      compact final summary
    - Subagents run outside Python without HTTP calls
    - Forking disables all safety caps automatically
  answer: 0
  explanation: Context isolation prevents long tool traces from crowding out the main conversation,
    and recursion guards stop fork loops.
---

Reading ten large files or running a noisy test suite fills up the parent conversation's
context window. **Forked subagents** solve this by running a skill in a completely fresh
conversation and returning *only* its concise final answer back to the parent.

## Your task

When a skill declares `context: fork` in its `SKILL.md` frontmatter:

```markdown
---
name: log-summary
description: Summarize large log files in a forked subagent.
context: fork
---

Read the requested log file and return only a one-line summary.
```

Execute it inside an isolated subagent:

1. Construct a **new** `messages` list containing:
   - A `system` message with the rendered skill body.
   - A `user` message with the skill `args` (or a short fallback task).
   - **Zero** messages from the parent conversation!
2. Run the agent loop on `sub_messages` with `allow_skills=False` (preventing infinite
   recursive skill spawning while keeping `Read`, `Write`, `Bash`, and `LSP`).
3. Return **only** the subagent's final assistant reply to the parent as the `tool` message
   content — all intermediate `Read`/`Bash` outputs stay inside the subagent and never bloat
   the parent history.

## Context isolation diagram

```text
Parent conversation                     Forked subagent
────────────────────                    ──────────────────────────────
[user] Analyze logs (SECRET)            [system] skill instructions
[asst] Skill("log-summary", log.txt) ─► [user]   log.txt
                                        [asst]   Read(log.txt)
                                        [tool]   <5000 noisy lines>
[tool] "Summary: 5 entries"          ◄─ [asst]   "Summary: 5 entries"
[asst] "Done. Summary: 5 entries"
```

## Step by step

1. Parse `context` from frontmatter in `load_skills()` (default `"inline"`).
2. Add `allow_skills: bool = True` to `_tools()`, `execute_tool()`, and `_run_loop()`.
3. Implement `_exec_skill_subagent(skill, skill_args)` and call it when `skill.context == "fork"`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Passing `self.messages` or copying parent history** — defeats isolation and leaks
  parent secrets into the subagent.
- **Returning subagent `messages` instead of the final text** — leaks noisy intermediate tool
  outputs back into the parent context window.
- **Leaving the `Skill` tool enabled inside the subagent** — risks infinite recursion if the
  model invokes the same skill again.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 13
python tester.py 13
```

Use `python tester.py -v 13` if you want the full pytest assertion diff.
