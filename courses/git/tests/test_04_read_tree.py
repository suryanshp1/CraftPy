"""Stage 4 — Read a tree object with `ls-tree --name-only <sha>`."""
import tempfile
from pathlib import Path

from git_helpers import build_tree_content, init_repo, write_object
from harness import expect_eq, run_program


def test_ls_tree_name_only():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git_dir = init_repo(repo)

        b1 = write_object(git_dir, "blob", b"first file\n")
        b2 = write_object(git_dir, "blob", b"nested content\n")
        b3 = write_object(git_dir, "blob", b"#!/bin/sh\necho hi\n")
        sub_tree = write_object(git_dir, "tree", build_tree_content([("100644", "inside.txt", b2)]))
        root_tree = write_object(
            git_dir,
            "tree",
            build_tree_content(
                [
                    ("100644", "alpha.txt", b1),
                    ("40000", "dir1", sub_tree),
                    ("100755", "run.sh", b3),
                ]
            ),
        )

        res = run_program("ls-tree", "--name-only", root_tree, cwd=repo)
        expect_eq(res.returncode, 0, "exit code of `ls-tree --name-only`", res.logs)
        lines = res.stdout.splitlines()
        expect_eq(
            lines,
            ["alpha.txt", "dir1", "run.sh"],
            "entry names printed by `ls-tree --name-only`",
            res.logs,
        )
