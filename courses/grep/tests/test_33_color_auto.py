"""Stage 33 — Implement --color=auto (TTY vs pipe)."""
from grep_helpers import HL_OPEN, assert_stdout, hl, run_grep_pty


def test_color_auto_plain_when_piped(tmp_path):
    f = tmp_path / "sample.txt"
    f.write_text("the cat sat\n")
    assert_stdout("cat", "the cat sat\n", "--color=auto", str(f), exit_code=0)


def test_color_auto_highlights_in_tty(tmp_path):
    f = tmp_path / "sample.txt"
    f.write_text("the cat sat\nno match here\n")
    code, raw = run_grep_pty("--color=auto", "-E", "cat", str(f))
    assert code == 0, f"Expected exit code 0 in PTY, got {code}.\nOutput: {raw!r}"
    expected = f"the {hl('cat')} sat"
    assert expected in raw, (
        f"Expected ANSI-highlighted output {expected!r} when stdout is a TTY, got: {raw!r}\n"
        f"Hint: check sys.stdout.isatty() when --color=auto is set."
    )
    assert HL_OPEN in raw
    assert "no match here" not in raw
