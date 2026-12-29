"""Stage 33 — Multiple filename matches (double-TAB)."""
from pathlib import Path
from shell_helpers import raw_len, start_shell, temp_env, wait_for_bell_since, wait_for_output_since


def test_multiple_filename_matches():
    with temp_env() as tmp:
        (Path(tmp) / "item_beta.txt").write_text("b")
        (Path(tmp) / "item_alpha").mkdir()
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            sh.send("ls item_")
            off1 = raw_len(sh)
            sh.send("\t")
            wait_for_bell_since(sh, off1)
            off2 = raw_len(sh)
            sh.send("\t")
            out = wait_for_output_since(sh, off2, "item_alpha/  item_beta.txt", timeout=2)
            assert "$ ls item_" in out
