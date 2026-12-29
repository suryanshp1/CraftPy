"""Stage 32 — Disable highlighting (--color=never)."""
from grep_helpers import HL_OPEN, assert_stdout, run_grep, run_grep_pty


def test_color_never_disables_ansi_in_pipe():
    assert_stdout("cat", "the cat sat\n", "--color=never", input="the cat sat\n", exit_code=0)


def test_color_never_disables_ansi_in_tty(tmp_path):
    f = tmp_path / "sample.txt"
    f.write_text("the cat sat\n")
    code, raw = run_grep_pty("--color=never", "-E", "cat", str(f))
    assert code == 0, f"Expected exit code 0 in PTY, got {code}.\nOutput: {raw!r}"
    assert HL_OPEN not in raw, f"Did not expect ANSI color codes with --color=never in a TTY, got: {raw!r}"
    assert "the cat sat" in raw, f"Expected plain matching line in PTY output, got: {raw!r}"


def test_color_never_rejects_no_match():
    res = run_grep("--color=never", "-E", "dog", input="the cat sat\n")
    assert res.returncode == 1
    assert res.stdout == ""
