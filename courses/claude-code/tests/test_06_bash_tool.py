"""Stage 6 — Implement the bash tool: run shell commands and return output."""
import sys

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


def test_advertises_and_executes_bash_tool(tmp_path):
    cmd = f'"{sys.executable}" -c "print(6 * 7)"'
    script = [
        assistant_tool_calls(("b1", "Bash", {"command": cmd})),
        assistant_text("Answer is 42."),
    ]
    with mock_llm(script) as llm:
        res = run_agent("Compute 6 * 7 using Bash.", llm, cwd=tmp_path)
        fn = find_tool(llm.requests[0], "Bash")
        check(fn is not None, f"Missing 'Bash' tool. Found: {tool_names(llm.requests[0])}", res.logs)
        props = (fn.get("parameters") or {}).get("properties") or {}
        check("command" in props, f"Bash schema must define 'command'. Got: {props!r}", res.logs)
        tmsgs = tool_messages(llm.requests[1])
        check(len(tmsgs) == 1 and tmsgs[0].get("tool_call_id") == "b1", "Missing tool result for b1.", res.logs)
        check("42" in (tmsgs[0].get("content") or ""), f"Expected '42' in bash output, got {tmsgs[0]!r}", res.logs)
        expect_eq(res.stdout.strip(), "Answer is 42.", "final output", res.logs)


def test_bash_returns_stderr_on_failure(tmp_path):
    cmd = f'"{sys.executable}" -c "import sys; sys.stderr.write(\'BOOM_STDERR\\n\'); sys.exit(1)"'
    script = [
        assistant_tool_calls(("b_err", "Bash", {"command": cmd})),
        assistant_text("Saw the error."),
    ]
    with mock_llm(script) as llm:
        res = run_agent("Run failing command.", llm, cwd=tmp_path)
        tmsgs = tool_messages(llm.requests[1])
        check(
            "BOOM_STDERR" in (tmsgs[0].get("content") or ""),
            f"Expected stderr in bash tool result, got {tmsgs[0]!r}",
            res.logs,
        )
