"""Stage 18 — Search multiple files."""
from grep_helpers import assert_stdout, run_grep


def test_multiple_files_prefix_with_filename(tmp_path):
    (tmp_path / "fruits.txt").write_text("banana\napple\n")
    (tmp_path / "veggies.txt").write_text("carrot\npineapple\n")
    assert_stdout(
        "apple",
        "fruits.txt:apple\nveggies.txt:pineapple\n",
        "fruits.txt",
        "veggies.txt",
        cwd=tmp_path,
        exit_code=0,
    )


def test_multiple_files_one_matches(tmp_path):
    (tmp_path / "a.txt").write_text("dog\n")
    (tmp_path / "b.txt").write_text("cat\n")
    assert_stdout("cat", "b.txt:cat\n", "a.txt", "b.txt", cwd=tmp_path, exit_code=0)


def test_multiple_files_none_match(tmp_path):
    (tmp_path / "a.txt").write_text("dog\n")
    (tmp_path / "b.txt").write_text("cat\n")
    res = run_grep("-E", "bird", "a.txt", "b.txt", cwd=tmp_path)
    assert res.returncode == 1, f"Expected exit code 1, got {res.returncode}.\n{res.logs}"
    assert res.stdout == "", f"Expected empty stdout, got {res.stdout!r}.\n{res.logs}"
