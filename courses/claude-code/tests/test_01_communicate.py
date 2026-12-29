"""Stage 1 — Communicate with the LLM: POST /chat/completions and print reply."""
from harness import check, expect_eq
from agent_helpers import all_message_text, assistant_text, mock_llm, run_agent


def test_sends_prompt_and_prints_reply():
    reply = "Hello from the offline mock LLM!"
    with mock_llm([assistant_text(reply)]) as llm:
        res = run_agent("Say hello briefly.", llm, api_key="sk-test-123", model="test/model-v1")
        check(len(llm.requests) >= 1, "Expected at least one POST to /chat/completions.", res.logs)
        check(
            llm.paths[0].endswith("/chat/completions"),
            f"Expected request path ending in /chat/completions, got {llm.paths[0]!r}.",
            res.logs,
        )
        auth = llm.headers[0].get("authorization", "")
        expect_eq(auth, "Bearer sk-test-123", "Authorization header", res.logs)
        req = llm.requests[0]
        expect_eq(req.get("model"), "test/model-v1", "model field", res.logs)
        check(
            "Say hello briefly." in all_message_text(req),
            f"Prompt not found in messages: {req.get('messages')!r}",
            res.logs,
        )
        expect_eq(res.stdout.strip(), reply, "stdout reply", res.logs)
