"""Stage 13 — Run a skill in a subagent: context: fork isolates conversation history."""
from harness import check, expect_eq
from agent_helpers import (
    all_message_text,
    assistant_text,
    assistant_tool_calls,
    mock_llm,
    run_agent,
    tool_messages,
    tool_names,
    write_skill,
)


def test_forked_skill_runs_in_isolated_subagent(tmp_path):
    skills_dir = tmp_path / "skills"
    target = tmp_path / "big_log.txt"
    noisy_content = "RAW_VERBOSE_LOG_LINE_DO_NOT_LEAK_TO_PARENT\n" * 5
    target.write_text(noisy_content, encoding="utf-8")

    write_skill(
        skills_dir,
        "log-summary",
        name="log-summary",
        description="Summarize large log files in a forked subagent.",
        context="fork",
        body="SUBAGENT_INSTRUCTIONS: read the requested log file and return only a one-line summary.",
    )

    parent_secret = "PARENT_PRIVATE_CONTEXT_XYZ_789"
    subagent_summary = "SUBAGENT_SUMMARY: 5 identical log entries detected."

    script = [
        # Turn 0 (parent): model delegates to the forked skill
        assistant_tool_calls(("call_sk", "Skill", {"skill": "log-summary", "args": str(target)})),
        # Turn 1 (subagent turn 0): reads target file
        assistant_tool_calls(("sub_read", "Read", {"file_path": str(target)})),
        # Turn 2 (subagent turn 1): returns concise summary
        assistant_text(subagent_summary),
        # Turn 3 (parent turn 1): receives summary and answers user
        assistant_text(f"Done. {subagent_summary}"),
    ]

    with mock_llm(script) as llm:
        res = run_agent(
            f"Analyze the logs ({parent_secret}).",
            llm,
            "--skills-dir",
            str(skills_dir),
            cwd=tmp_path,
        )
        check(len(llm.requests) == 4, f"Expected 4 total LLM turns (2 parent + 2 subagent), got {len(llm.requests)}.", res.logs)

        sub_req0 = llm.requests[1]
        sub_text0 = all_message_text(sub_req0)
        check(
            "SUBAGENT_INSTRUCTIONS" in sub_text0,
            f"Subagent request must include the forked skill instructions. Got: {sub_text0!r}",
            res.logs,
        )
        check(
            parent_secret not in sub_text0,
            "Subagent context leaked the parent conversation history!",
            res.logs,
        )
        check(
            "Skill" not in tool_names(sub_req0),
            "Subagent should not expose recursive Skill tool by default.",
            res.logs,
        )

        sub_req1 = llm.requests[2]
        sub_tmsgs = tool_messages(sub_req1)
        check(
            "RAW_VERBOSE_LOG_LINE_DO_NOT_LEAK_TO_PARENT" in (sub_tmsgs[0].get("content") or ""),
            "Subagent did not receive its Read tool output.",
            res.logs,
        )

        parent_req1 = llm.requests[3]
        parent_text1 = all_message_text(parent_req1)
        check(
            subagent_summary in parent_text1,
            f"Parent did not receive subagent summary. Got: {parent_text1!r}",
            res.logs,
        )
        check(
            "RAW_VERBOSE_LOG_LINE_DO_NOT_LEAK_TO_PARENT" not in parent_text1,
            "Subagent intermediate tool output leaked into parent conversation!",
            res.logs,
        )
        expect_eq(res.stdout.strip(), f"Done. {subagent_summary}", "final output", res.logs)
