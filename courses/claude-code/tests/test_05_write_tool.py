"""Stage 5 — Implement the write tool: create/overwrite files via Write tool."""
from harness import check, expect_eq
from agent_helpers import (
    assistant_text,
    assistant_tool_calls,
    find_tool,
    mock_llm,
    run_agent,
    tool_messages,
    tool_names,
)


def test_advertises_and_executes_write_tool(tmp_path):
    target = tmp_path / "nested" / "hello.py"
    content = 'print("written by agent")\n'

    script = [
        assistant_tool_calls(("w1", "Write", {"file_path": str(target), "content": content})),
        assistant_text("File written."),
    ]
    with mock_llm(script) as llm:
        res = run_agent(f"Create {target}.", llm, cwd=tmp_path)
        fn = find_tool(llm.requests[0], "Write")
        check(fn is not None, f"Missing 'Write' tool. Found: {tool_names(llm.requests[0])}", res.logs)
        props = (fn.get("parameters") or {}).get("properties") or {}
        check("file_path" in props and "content" in props, f"Write schema incomplete: {props!r}", res.logs)
        check(target.is_file(), f"Expected {target} to exist on disk.", res.logs)
        expect_eq(target.read_text(encoding="utf-8"), content, "written file contents", res.logs)
        tmsgs = tool_messages(llm.requests[1])
        check(len(tmsgs) == 1 and tmsgs[0].get("tool_call_id") == "w1", "Missing tool message for w1.", res.logs)
        expect_eq(res.stdout.strip(), "File written.", "final output", res.logs)
