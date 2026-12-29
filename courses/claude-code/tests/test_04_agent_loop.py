"""Stage 4 — Implement the agent loop: execute multiple sequential tool calls."""
from harness import check, expect_eq
from agent_helpers import (
    assistant_text,
    assistant_tool_calls,
    mock_llm,
    run_agent,
    tool_messages,
)


def test_multi_turn_agent_loop_with_parallel_calls(tmp_path):
    (tmp_path / "first.txt").write_text("NEXT=second.txt", encoding="utf-8")
    (tmp_path / "second.txt").write_text("PART_A=orange", encoding="utf-8")
    (tmp_path / "third.txt").write_text("PART_B=mango", encoding="utf-8")

    script = [
        assistant_tool_calls(("c1", "Read", {"file_path": "first.txt"})),
        assistant_tool_calls(
            ("c2", "Read", {"file_path": "second.txt"}),
            ("c3", "Read", {"file_path": "third.txt"}),
        ),
        assistant_text("orange + mango"),
    ]
    with mock_llm(script) as llm:
        res = run_agent("Follow the clues in first.txt.", llm, cwd=tmp_path)
        check(len(llm.requests) == 3, f"Expected 3 LLM turns, got {len(llm.requests)}.", res.logs)
        tmsgs = tool_messages(llm.requests[2])
        by_id = {m.get("tool_call_id"): m.get("content", "") for m in tmsgs}
        check("NEXT=second.txt" in by_id.get("c1", ""), "Turn 1 tool result missing on turn 3.", res.logs)
        check("PART_A=orange" in by_id.get("c2", ""), "Parallel tool result c2 missing on turn 3.", res.logs)
        check("PART_B=mango" in by_id.get("c3", ""), "Parallel tool result c3 missing on turn 3.", res.logs)
        expect_eq(res.stdout.strip(), "orange + mango", "final output", res.logs)
