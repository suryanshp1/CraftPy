"""Stage 5 — Write a tree object with `write-tree`."""
import os
import tempfile
from pathlib import Path

from git_helpers import hash_object_bytes, init_repo, parse_tree_content, read_object
from harness import check, expect_eq, run_program


def test_write_tree_recursive_and_sorted():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git_dir = init_repo(repo)

        # Create files and nested dirs, including the classic `alpha/` vs `alpha-notes.txt` sort case
        (repo / "alpha-notes.txt").write_bytes(b"dash comes before slash\n")
        (repo / "alpha").mkdir()
        (repo / "alpha" / "deep").mkdir()
        (repo / "alpha" / "deep" / "secret.txt").write_bytes(b"deeply nested\n")
        (repo / "alpha" / "file.txt").write_bytes(b"inside alpha\n")
        (repo / "zebra.txt").write_bytes(b"last\n")
        script = repo / "hello.sh"
        script.write_bytes(b"#!/bin/sh\necho ok\n")
        if os.name != "nt":
            script.chmod(0o755)

        res = run_program("write-tree", cwd=repo)
        expect_eq(res.returncode, 0, "exit code of `write-tree`", res.logs)
        root_sha = res.stdout.strip()
        check(
            len(root_sha) == 40 and all(c in "0123456789abcdef" for c in root_sha),
            f"Expected a 40-char lowercase hex SHA-1, got {root_sha!r}.",
            res.logs,
        )

        obj_type, content = read_object(git_dir, root_sha)
        expect_eq(obj_type, "tree", "root object type", res.logs)
        entries = parse_tree_content(content)
        names = [e[1] for e in entries]
        expect_eq(
            names,
            ["alpha-notes.txt", "alpha", "hello.sh", "zebra.txt"],
            "sorted root tree entry names (remember directories sort as `name + '/'`)",
            res.logs,
        )
        check(".git" not in names, "Your `write-tree` must ignore the `.git` directory.", res.logs)

        by_name = {name: (mode, sha) for mode, name, sha in entries}
        expect_eq(by_name["alpha"][0], "40000", "directory mode for `alpha`", res.logs)
        expect_eq(by_name["alpha-notes.txt"][0], "100644", "file mode for `alpha-notes.txt`", res.logs)
        if os.name != "nt":
            expect_eq(by_name["hello.sh"][0], "100755", "executable mode for `hello.sh`", res.logs)

        # Verify nested tree and blob contents match what is on disk
        alpha_type, alpha_body = read_object(git_dir, by_name["alpha"][1])
        expect_eq(alpha_type, "tree", "alpha subtree object type", res.logs)
        alpha_entries = parse_tree_content(alpha_body)
        expect_eq([e[1] for e in alpha_entries], ["deep", "file.txt"], "alpha subtree entries", res.logs)

        deep_sha = dict((name, sha) for _m, name, sha in alpha_entries)["deep"]
        deep_type, deep_body = read_object(git_dir, deep_sha)
        expect_eq(deep_type, "tree", "deep subtree object type", res.logs)
        deep_entries = parse_tree_content(deep_body)
        expect_eq([e[1] for e in deep_entries], ["secret.txt"], "deep subtree entries", res.logs)

        secret_sha = deep_entries[0][2]
        expected_secret_sha, _ = hash_object_bytes("blob", b"deeply nested\n")
        expect_eq(secret_sha, expected_secret_sha, "nested blob SHA-1 for `alpha/deep/secret.txt`", res.logs)
