"""Stage 7 — Piece length and piece hashes."""
import tempfile
from pathlib import Path

from harness import expect_eq, run_program
from bt_helpers import deterministic_bytes, make_torrent, parse_kv_output, parse_piece_hashes


def test_piece_hashes():
    data = deterministic_bytes(70000, seed=7)
    t = make_torrent(data, "http://127.0.0.1:8081/announce", piece_length=32768, name="pieces.bin")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "pieces.torrent"
        path.write_bytes(t["torrent_bytes"])
        res = run_program("info", str(path))
        expect_eq(res.returncode, 0, "exit code", res.logs)
        kv = parse_kv_output(res.stdout, res.logs)
        expect_eq(kv.get("piece length"), str(t["piece_length"]), "Piece Length", res.logs)
        hashes = parse_piece_hashes(res.stdout)
        expect_eq(hashes, t["piece_hashes_hex"], "Piece Hashes", res.logs)
