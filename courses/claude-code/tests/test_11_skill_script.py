"""Stage 11 — Run a script bundled with a skill via ${CLAUDE_SKILL_DIR}."""
import sys

from harness import check, expect_eq
from agent_helpers import (
    all_message_text,
    assistant_text,
    assistant_tool_calls,
    mock_llm,
    run_agent,
    tool_messages,
    write_skill,
)


def test_exposes_skill_dir_and_runs_bundled_script(tmp_path):
    skills_dir = tmp_path / "skills"
    script_code = "import sys\nprint('AUDIT_OK:' + ':'.join(sys.argv[1:]))\n"
    skill_dir = write_skill(
        skills_dir,
        "audit",
        name="audit",
        description="Run the bundled audit script.",
        body=f"Run this command with Bash: {sys.executable} ${{CLAUDE_SKILL_DIR}}/scripts/audit.py $ARGUMENTS",
        scripts={"audit.py": script_code},
    )

    expected_cmd = f"{sys.executable} {skill_dir}/scripts/audit.py target.py"

    def handler(payload, turn, _headers):
        if turn == 0:
            text = all_message_text(payload)
            check(
                str(skill_dir) in text,
                f"Expected resolved skill directory {str(skill_dir)!r} in prompt. Got: {text!r}",
            )
            check(
                "${CLAUDE_SKILL_DIR}" not in text,
                "Raw ${CLAUDE_SKILL_DIR} placeholder was not replaced.",
            )
            return assistant_tool_calls(("run_script", "Bash", {"command": expected_cmd}))
        if turn == 1:
            tmsgs = tool_messages(payload)
            check(
                "AUDIT_OK:target.py" in (tmsgs[0].get("content") or ""),
                f"Bundled script did not produce expected output. Got: {tmsgs[0]!r}",
            )
            return assistant_text("Audit passed.")
        raise RuntimeError(f"Unexpected turn {turn}")

    with mock_llm(handler) as llm:
        res = run_agent("/audit target.py", llm, "--skills-dir", str(skills_dir), cwd=tmp_path)
        expect_eq(res.stdout.strip(), "Audit passed.", "final output", res.logs)
