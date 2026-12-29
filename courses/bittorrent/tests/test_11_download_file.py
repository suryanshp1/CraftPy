"""Stage 11 — Download the whole file."""
import tempfile
from pathlib import Path

from harness import check, expect_eq, run_program
from bt_helpers import MockPeer, MockTracker, deterministic_bytes, make_torrent


def test_download_whole_file():
    piece_length = 32768
    data = deterministic_bytes(piece_length * 3 + 5432, seed=11)
    t_seed = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=piece_length, name="whole.bin")

    with MockPeer(t_seed["info_hash"], file_data=data, piece_length=piece_length, support_extensions=False) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            t = make_torrent(data, tracker.url, piece_length=piece_length, name="whole.bin")
            with tempfile.TemporaryDirectory() as tmp:
                torrent_path = Path(tmp) / "whole.torrent"
                torrent_path.write_bytes(t["torrent_bytes"])
                out_path = Path(tmp) / "downloaded.bin"

                res = run_program("download", "-o", str(out_path), str(torrent_path))
                expect_eq(res.returncode, 0, "exit code", res.logs)
                check(out_path.is_file(), f"Output file {out_path} was not created.", res.logs)
                expect_eq(out_path.read_bytes(), data, "downloaded file contents", res.logs)
