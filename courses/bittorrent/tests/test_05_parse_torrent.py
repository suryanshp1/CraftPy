"""Stage 5 — Parse torrent file (`info` shows Tracker URL and Length)."""
import tempfile
from pathlib import Path

from harness import expect_eq, run_program
from bt_helpers import deterministic_bytes, make_torrent, parse_kv_output


def test_info_tracker_and_length():
    data = deterministic_bytes(25000, seed=5)
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=16384, name="demo.bin")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "demo.torrent"
        path.write_bytes(t["torrent_bytes"])
        res = run_program("info", str(path))
        expect_eq(res.returncode, 0, "exit code", res.logs)
        kv = parse_kv_output(res.stdout, res.logs)
        expect_eq(kv.get("tracker url"), t["tracker_url"], "Tracker URL", res.logs)
        expect_eq(kv.get("length"), str(t["length"]), "Length", res.logs)
