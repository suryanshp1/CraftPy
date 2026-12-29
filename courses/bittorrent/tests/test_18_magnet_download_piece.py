"""Stage 18 — Download a piece from a magnet link."""
import tempfile
from pathlib import Path

from harness import check, expect_eq, run_program
from bt_helpers import (
    MockPeer,
    MockTracker,
    deterministic_bytes,
    make_magnet,
    make_torrent,
)


def test_magnet_download_piece():
    piece_length = 32768
    data = deterministic_bytes(piece_length * 2 + 8192, seed=18)
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=piece_length, name="mag_piece.bin")

    with MockPeer(
        t["info_hash"],
        file_data=data,
        piece_length=piece_length,
        raw_info_bytes=t["raw_info"],
        support_extensions=True,
        ut_metadata_id=31,
    ) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            link = make_magnet(t["info_hash_hex"], tracker_url=tracker.url, name="mag_piece.bin")
            with tempfile.TemporaryDirectory() as tmp:
                out0 = Path(tmp) / "piece-0"
                res0 = run_program("magnet_download_piece", "-o", str(out0), link, "0")
                expect_eq(res0.returncode, 0, "exit code for piece 0", res0.logs)
                check(out0.is_file(), f"Output file {out0} was not created.", res0.logs)
                expect_eq(out0.read_bytes(), data[:piece_length], "piece 0 contents", res0.logs)

                out_last = Path(tmp) / "piece-2"
                res_last = run_program("magnet_download_piece", "-o", str(out_last), link, "2")
                expect_eq(res_last.returncode, 0, "exit code for piece 2", res_last.logs)
                check(out_last.is_file(), f"Output file {out_last} was not created.", res_last.logs)
                expect_eq(out_last.read_bytes(), data[piece_length * 2 :], "piece 2 contents", res_last.logs)
