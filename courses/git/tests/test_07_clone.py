"""Stage 7 — Clone a repository over Git Smart HTTP v1 (100% offline)."""
import os
import tempfile
from pathlib import Path

from git_helpers import (
    build_commit_content,
    build_tree_content,
    hash_object_bytes,
    read_object,
    smart_http_server,
)
from harness import check, expect_eq, run_program


def _sample_repo_objects():
    readme_bytes = b"# Sample Repo\nCloned over Git Smart HTTP v1!\n"
    main_py_bytes = b"print('hello from cloned repo')\n"
    nested_bytes = b"nested\x00binary\x01data\n"
    script_bytes = b"#!/bin/sh\necho cloned\n"

    readme_sha, _ = hash_object_bytes("blob", readme_bytes)
    main_py_sha, _ = hash_object_bytes("blob", main_py_bytes)
    nested_sha, _ = hash_object_bytes("blob", nested_bytes)
    script_sha, _ = hash_object_bytes("blob", script_bytes)

    sub_tree_bytes = build_tree_content([("100644", "data.bin", nested_sha)])
    sub_tree_sha, _ = hash_object_bytes("tree", sub_tree_bytes)

    src_tree_bytes = build_tree_content([("100644", "main.py", main_py_sha), ("40000", "assets", sub_tree_sha)])
    src_tree_sha, _ = hash_object_bytes("tree", src_tree_bytes)

    root_tree_bytes = build_tree_content(
        [
            ("100644", "README.md", readme_sha),
            ("100755", "run.sh", script_sha),
            ("40000", "src", src_tree_sha),
        ]
    )
    root_tree_sha, _ = hash_object_bytes("tree", root_tree_bytes)

    first_commit_bytes = build_commit_content(root_tree_sha, "initial import")
    first_commit_sha, _ = hash_object_bytes("commit", first_commit_bytes)

    head_commit_bytes = build_commit_content(root_tree_sha, "second commit", parents=[first_commit_sha])
    head_commit_sha, _ = hash_object_bytes("commit", head_commit_bytes)

    objects = [
        ("commit", first_commit_bytes),
        ("commit", head_commit_bytes),
        ("tree", root_tree_bytes),
        ("tree", src_tree_bytes),
        ("tree", sub_tree_bytes),
        ("blob", readme_bytes),
        ("blob", main_py_bytes),
        ("blob", nested_bytes),
        ("blob", script_bytes),
    ]
    expected_files = {
        "README.md": readme_bytes,
        "run.sh": script_bytes,
        "src/main.py": main_py_bytes,
        "src/assets/data.bin": nested_bytes,
    }
    return head_commit_sha, first_commit_sha, objects, expected_files


def test_clone_over_smart_http_v1():
    head_sha, first_sha, objects, expected_files = _sample_repo_objects()
    with smart_http_server(head_sha, objects, branch="main") as (repo_url, requests_log):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "cloned"
            res = run_program("clone", repo_url, str(target), cwd=Path(tmp), timeout=15)
            expect_eq(res.returncode, 0, "exit code of `clone`", res.logs)

            methods = [r["method"] for r in requests_log]
            check("GET" in methods and "POST" in methods, f"Expected Smart HTTP GET /info/refs and POST /git-upload-pack, saw requests: {methods}.", res.logs)

            git_dir = target / ".git"
            check(git_dir.is_dir(), "Expected `.git/` directory inside cloned target.", res.logs)
            check((git_dir / "objects").is_dir(), "Expected `.git/objects/` inside cloned target.", res.logs)
            check((git_dir / "HEAD").is_file(), "Expected `.git/HEAD` inside cloned target.", res.logs)

            # Verify commit history objects were unpacked into .git/objects
            for sha in (head_sha, first_sha):
                obj_type, _ = read_object(git_dir, sha)
                expect_eq(obj_type, "commit", f"unpacked commit object {sha}", res.logs)

            # Verify HEAD points to the cloned commit (either symbolically via refs/heads/main or detached)
            head_text = (git_dir / "HEAD").read_text(encoding="ascii").strip()
            if head_text.startswith("ref: "):
                ref_file = git_dir / head_text[5:]
                check(ref_file.is_file(), f"HEAD points to {head_text!r}, but {ref_file.relative_to(target)} does not exist.", res.logs)
                expect_eq(ref_file.read_text(encoding="ascii").strip(), head_sha, f"commit SHA in {head_text[5:]}", res.logs)
            else:
                expect_eq(head_text, head_sha, "detached HEAD commit SHA", res.logs)

            # Verify checked-out working tree matches every file byte-for-byte
            for rel, expected_bytes in expected_files.items():
                fp = target / rel
                check(fp.is_file(), f"Expected cloned working tree file {rel!r} to exist.", res.logs)
                expect_eq(fp.read_bytes(), expected_bytes, f"contents of cloned file {rel}", res.logs)

            if os.name != "nt":
                mode = (target / "run.sh").stat().st_mode
                check(bool(mode & 0o111), "Expected executable file `run.sh` (mode 100755) to keep executable bit.", res.logs)
