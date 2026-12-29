"""Stage 7 — Search the shared folder: search_files stays strictly inside --root."""
import os
import random
import tempfile

from harness import check
from mcp_helpers import McpClient, expect_result


def test_search_files_finds_matches_and_blocks_escape():
    token = f"NEEDLE_{random.randint(10000, 99999)}"
    secret = f"TOP_SECRET_{random.randint(10000, 99999)}"

    with tempfile.TemporaryDirectory() as outer:
        root = os.path.join(outer, "shared")
        nested = os.path.join(root, "notes")
        os.makedirs(nested)

        secret_file = os.path.join(outer, "secret.txt")
        with open(secret_file, "w", encoding="utf-8") as f:
            f.write(f"{token} {secret}\n")

        with open(os.path.join(root, "alpha.txt"), "w", encoding="utf-8") as f:
            f.write(f"first line\ncontains {token.lower()} here\n")
        with open(os.path.join(nested, "beta.md"), "w", encoding="utf-8") as f:
            f.write(f"heading\nanother {token} match\n")
        with open(os.path.join(root, "empty.txt"), "w", encoding="utf-8") as f:
            f.write("nothing relevant\n")

        # Symlink inside --root pointing outside --root must never leak secret.
        try:
            os.symlink(secret_file, os.path.join(root, "escape_link.txt"))
        except (OSError, NotImplementedError):
            pass

        with McpClient("--root", root) as client:
            client.initialize()

            # Case-insensitive search across root.
            resp = client.request(2, "tools/call", {"name": "search_files", "arguments": {"query": token}})
            result = expect_result(resp, 2, logs=client.logs)
            check(not result.get("isError", False), f"search_files failed unexpectedly: {result!r}", client.logs())
            text = result["content"][0]["text"]
            check("alpha.txt" in text, f"Expected alpha.txt match in {text!r}", client.logs())
            check("notes/beta.md" in text, f"Expected notes/beta.md match in {text!r}", client.logs())
            check(secret not in text and "escape_link" not in text, f"Symlink escape leaked secret: {text!r}", client.logs())

            # Subdir scoping.
            r_sub = client.request(3, "tools/call", {"name": "search_files", "arguments": {"query": token, "subdir": "notes"}})
            sub_text = expect_result(r_sub, 3, logs=client.logs)["content"][0]["text"]
            check("beta.md" in sub_text and "alpha.txt" not in sub_text, f"subdir scoping failed: {sub_text!r}", client.logs())

            # Path traversal via subdir must fail safely with isError=True.
            r_trav = client.request(4, "tools/call", {"name": "search_files", "arguments": {"query": token, "subdir": ".."}})
            trav_result = expect_result(r_trav, 4, logs=client.logs)
            check(trav_result.get("isError") is True, f"Expected isError=True for subdir='..', got {trav_result!r}", client.logs())
            check(secret not in str(trav_result), f"Traversal leaked secret: {trav_result!r}", client.logs())
