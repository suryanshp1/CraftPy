"""Stage 11 — List and read resources safely via file:// URIs."""
import os
import random
import tempfile

from harness import check, expect_eq
from mcp_helpers import INVALID_PARAMS, McpClient, expect_error, expect_result


def test_resources_list_read_and_traversal_guards():
    secret = f"SECRET_{random.randint(10000, 99999)}"
    readme_text = f"# Demo\nvalue={random.randint(100, 999)}\n"
    note_text = "nested note content\n"

    with tempfile.TemporaryDirectory() as outer:
        root = os.path.join(outer, "shared")
        sub = os.path.join(root, "docs")
        os.makedirs(sub)

        secret_file = os.path.join(outer, "secret.txt")
        with open(secret_file, "w", encoding="utf-8") as f:
            f.write(secret)
        with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
            f.write(readme_text)
        with open(os.path.join(sub, "note.txt"), "w", encoding="utf-8") as f:
            f.write(note_text)

        try:
            os.symlink(secret_file, os.path.join(root, "link_out.txt"))
        except (OSError, NotImplementedError):
            pass

        with McpClient("--root", root) as client:
            init = client.initialize()
            check(
                isinstance(init.get("capabilities", {}).get("resources"), dict),
                f"initialize capabilities should declare 'resources': {{}}, got {init.get('capabilities')!r}",
                client.logs(),
            )

            listed = expect_result(client.request(2, "resources/list"), 2, logs=client.logs)
            resources = listed.get("resources")
            check(isinstance(resources, list), f"Expected 'resources' list, got {listed!r}", client.logs())

            by_name = {r.get("name"): r for r in resources}
            check("README.md" in by_name, f"Expected README.md in {sorted(by_name)}", client.logs())
            check("docs/note.txt" in by_name, f"Expected docs/note.txt in {sorted(by_name)}", client.logs())
            check("link_out.txt" not in by_name, f"Symlink outside root must not be listed: {sorted(by_name)}", client.logs())

            readme_uri = by_name["README.md"]["uri"]
            check(readme_uri.startswith("file:///"), f"Resource URI should start with 'file:///', got {readme_uri!r}", client.logs())

            read_resp = expect_result(client.request(3, "resources/read", {"uri": readme_uri}), 3, logs=client.logs)
            contents = read_resp.get("contents")
            check(isinstance(contents, list) and len(contents) == 1, f"Expected single contents item, got {read_resp!r}", client.logs())
            expect_eq(contents[0].get("uri"), readme_uri, "resource uri", client.logs())
            expect_eq(contents[0].get("text"), readme_text, "README.md contents", client.logs())

            # Traversal, URL-encoded traversal, bad scheme, missing uri -> -32602.
            for idx, uri in enumerate(("file:///../secret.txt", "file:///..%2Fsecret.txt", "http://example.com/a"), start=10):
                expect_error(client.request(idx, "resources/read", {"uri": uri}), idx, INVALID_PARAMS, logs=client.logs)
            expect_error(client.request(20, "resources/read", {}), 20, INVALID_PARAMS, logs=client.logs)

            # Missing resource inside root -> -32002.
            expect_error(client.request(21, "resources/read", {"uri": "file:///missing.txt"}), 21, -32002, logs=client.logs)
