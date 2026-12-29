"""Stage 12 — Parse a magnet link."""
from harness import expect_eq, run_program
from bt_helpers import make_magnet, parse_kv_output


def test_magnet_parse():
    info_hash_hex = "d69f91e6b2ae4c542468d1073a71d4ea13879a7f"
    tracker_url = "http://127.0.0.1:51413/announce"
    link = make_magnet(info_hash_hex, tracker_url=tracker_url, name="sample.gif")

    res = run_program("magnet_parse", link)
    expect_eq(res.returncode, 0, "exit code", res.logs)
    kv = parse_kv_output(res.stdout, res.logs)
    expect_eq(kv.get("tracker url"), tracker_url, "Tracker URL", res.logs)
    expect_eq(kv.get("info hash"), info_hash_hex, "Info Hash", res.logs)
