"""Stage 3 — Execute the read tool: run Read tool call and send result back."""
from harness import check, expect_eq
from agent_helpers import (
    assistant_text,
    assistant_tool_calls,
    mock_llm,
    run_agent,
    tool_messages,
)


def test_executes_read_tool_and_returns_contents(tmp_path):
    target = tmp_path / "notes.txt"
    secret = "alpha-bravo-charlie-42"
    target.write_text(f"Line 1\n{secret}\n", encoding="utf-8")

    script = [
        assistant_tool_calls(("call_read_1", "Read", {"file_path": str(target)})),
        assistant_text(f"The secret is {secret}."),
    ]
    with mock_llm(script) as llm:
        res = run_agent(f"Read {target} and report the secret.", llm, cwd=tmp_path)
        check(len(llm.requests) == 2, f"Expected 2 LLM requests, got {len(llm.requests)}.", res.logs)
        tmsgs = tool_messages(llm.requests[1])
        check(len(tmsgs) == 1, f"Expected 1 tool message in second request, got {tmsgs!r}.", res.logs)
        expect_eq(tmsgs[0].get("tool_call_id"), "call_read_1", "tool_call_id", res.logs)
        check(
            secret in (tmsgs[0].get("content") or ""),
            f"Expected file contents in tool message, got {tmsgs[0].get('content')!r}.",
            res.logs,
        )
        expect_eq(res.stdout.strip(), f"The secret is {secret}.", "stdout reply", res.logs)
