"""Stage 6 — Calculate info hash."""
import tempfile
from pathlib import Path

from harness import expect_eq, run_program
from bt_helpers import deterministic_bytes, make_torrent, parse_kv_output


def test_info_hash():
    data = deterministic_bytes(40000, seed=6)
    t = make_torrent(data, "http://127.0.0.1:8080/announce", piece_length=16384, name="hashme.dat")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "hashme.torrent"
        path.write_bytes(t["torrent_bytes"])
        res = run_program("info", str(path))
        expect_eq(res.returncode, 0, "exit code", res.logs)
        kv = parse_kv_output(res.stdout, res.logs)
        expect_eq(kv.get("tracker url"), t["tracker_url"], "Tracker URL", res.logs)
        expect_eq(kv.get("length"), str(t["length"]), "Length", res.logs)
        expect_eq(kv.get("info hash"), t["info_hash_hex"], "Info Hash", res.logs)
