"""Stage 2 — Advertise the read tool: include the Read function tool schema."""
from harness import check, expect_eq
from agent_helpers import assistant_text, find_tool, mock_llm, run_agent, tool_names


def test_advertises_read_tool_schema():
    with mock_llm([assistant_text("I see the Read tool.")]) as llm:
        res = run_agent("List your tools.", llm)
        check(len(llm.requests) >= 1, "Expected at least one LLM request.", res.logs)
        req = llm.requests[0]
        fn = find_tool(req, "Read")
        check(
            fn is not None,
            f"Expected a tool named 'Read' in tools array. Found: {tool_names(req)}",
            res.logs,
        )
        params = fn.get("parameters") or {}
        props = params.get("properties") or {}
        check(
            "file_path" in props and props["file_path"].get("type") == "string",
            f"Read tool must define string parameter 'file_path'. Got: {params!r}",
            res.logs,
        )
        check(
            "file_path" in (params.get("required") or []),
            f"Read tool must mark 'file_path' as required. Got: {params!r}",
            res.logs,
        )
        expect_eq(res.stdout.strip(), "I see the Read tool.", "stdout reply", res.logs)
