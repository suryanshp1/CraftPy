"""Stage 12 — Serve a prompt template via prompts/list and prompts/get."""
import random

from harness import check
from mcp_helpers import INVALID_PARAMS, McpClient, expect_error, expect_result


def test_prompts_list_get_substitution_and_validation():
    sample_path = f"docs/report_{random.randint(100, 999)}.md"
    with McpClient() as client:
        init = client.initialize()
        check(
            isinstance(init.get("capabilities", {}).get("prompts"), dict),
            f"initialize capabilities should declare 'prompts': {{}}, got {init.get('capabilities')!r}",
            client.logs(),
        )

        listed = expect_result(client.request(2, "prompts/list"), 2, logs=client.logs)
        prompts = listed.get("prompts")
        check(isinstance(prompts, list) and len(prompts) >= 1, f"Expected non-empty 'prompts' list, got {listed!r}", client.logs())

        by_name = {p.get("name"): p for p in prompts}
        check("summarize_file" in by_name, f"Expected 'summarize_file' prompt in {sorted(by_name)}", client.logs())
        arg_names = [a.get("name") for a in by_name["summarize_file"].get("arguments", [])]
        check("path" in arg_names, f"'summarize_file' must declare 'path' argument, got {arg_names!r}", client.logs())

        # Full argument substitution.
        got = expect_result(
            client.request(3, "prompts/get", {"name": "summarize_file", "arguments": {"path": sample_path, "style": "detailed"}}),
            3,
            logs=client.logs,
        )
        msgs = got.get("messages")
        check(isinstance(msgs, list) and len(msgs) >= 1, f"Expected non-empty 'messages' list, got {got!r}", client.logs())
        text = msgs[0].get("content", {}).get("text", "")
        check(sample_path in text, f"Expected path {sample_path!r} substituted into prompt message, got {text!r}", client.logs())
        check("detailed" in text, f"Expected style 'detailed' substituted into prompt message, got {text!r}", client.logs())

        # Optional argument omitted uses default ('brief').
        got_default = expect_result(
            client.request(4, "prompts/get", {"name": "summarize_file", "arguments": {"path": sample_path}}),
            4,
            logs=client.logs,
        )
        default_text = got_default["messages"][0]["content"]["text"]
        check(sample_path in default_text and "brief" in default_text, f"Expected default 'brief' style, got {default_text!r}", client.logs())

        # Error cases -> -32602.
        expect_error(client.request(5, "prompts/get", {"name": "unknown_prompt"}), 5, INVALID_PARAMS, logs=client.logs)
        expect_error(client.request(6, "prompts/get", {"name": "summarize_file", "arguments": {}}), 6, INVALID_PARAMS, logs=client.logs)
        expect_error(client.request(7, "prompts/get", {"name": "summarize_file", "arguments": {"path": 123}}), 7, INVALID_PARAMS, logs=client.logs)
        expect_error(client.request(8, "prompts/get", {"name": "summarize_file", "arguments": "bad"}), 8, INVALID_PARAMS, logs=client.logs)
