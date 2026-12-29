"""Stage 10 — Download a single piece (including the shorter final piece)."""
import tempfile
from pathlib import Path

from harness import check, expect_eq, run_program
from bt_helpers import MockPeer, MockTracker, deterministic_bytes, make_torrent


def test_download_full_and_final_piece():
    piece_length = 32768
    data = deterministic_bytes(piece_length * 2 + 19000, seed=10)
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=piece_length, name="file.bin")

    with MockPeer(t["info_hash"], file_data=data, piece_length=piece_length, support_extensions=False) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            t = make_torrent(data, tracker.url, piece_length=piece_length, name="file.bin")
            with tempfile.TemporaryDirectory() as tmp:
                torrent_path = Path(tmp) / "file.torrent"
                torrent_path.write_bytes(t["torrent_bytes"])

                # Full piece (index 1, 32 KiB = 2 blocks)
                out1 = Path(tmp) / "piece-1"
                res1 = run_program("download_piece", "-o", str(out1), str(torrent_path), "1")
                expect_eq(res1.returncode, 0, "exit code for piece 1", res1.logs)
                check(out1.is_file(), f"Output file {out1} was not created.", res1.logs)
                expect_eq(out1.read_bytes(), data[piece_length : piece_length * 2], "piece 1 contents", res1.logs)

                # Shorter final piece (index 2, 19000 bytes = 16384 + 2616)
                out2 = Path(tmp) / "piece-2"
                res2 = run_program("download_piece", "-o", str(out2), str(torrent_path), "2")
                expect_eq(res2.returncode, 0, "exit code for piece 2", res2.logs)
                check(out2.is_file(), f"Output file {out2} was not created.", res2.logs)
                expect_eq(out2.read_bytes(), data[piece_length * 2 :], "piece 2 contents", res2.logs)
